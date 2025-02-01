from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import logging
import asyncio
from dataclasses import dataclass
from datetime import datetime
import uuid

@dataclass
class AgentResult:
    """Standard result format for all agents."""
    agent_name: str
    task_id: str
    status: str  # success, failed, partial
    confidence_score: float  # 0.0 - 1.0
    data: Dict[str, Any]
    sources_used: List[str]
    issues_found: List[str]
    processing_time: float
    timestamp: datetime

class BaseAgent(ABC):
    """Base class for all validation agents."""

    def __init__(self, name: str, config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.config = config or {}
        self.logger = logging.getLogger(f"agent.{name}")

    @abstractmethod
    async def process(self, provider_data: Dict[str, Any], task_id: str) -> AgentResult:
        """Process provider data and return validation results."""
        pass

    def generate_task_id(self) -> str:
        """Generate unique task ID."""
        return str(uuid.uuid4())

    def calculate_confidence_score(self, validation_results: Dict[str, Any]) -> float:
        """Calculate overall confidence score based on validation results."""
        scores = []
        for source, result in validation_results.items():
            if isinstance(result, dict) and 'confidence' in result:
                scores.append(result['confidence'])
            elif isinstance(result, (int, float)):
                scores.append(float(result))

        if not scores:
            return 0.0

        return sum(scores) / len(scores)

    def log_result(self, result: AgentResult):
        """Log the agent result."""
        self.logger.info(
            f"Task {result.task_id} completed with status {result.status}, "
            f"confidence: {result.confidence_score:.2f}, "
            f"processing time: {result.processing_time:.2f}s"
        )

class AgentOrchestrator:
    """Orchestrates multiple agents for comprehensive provider validation."""

    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.logger = logging.getLogger("agent.orchestrator")

    def register_agent(self, agent: BaseAgent):
        """Register an agent with the orchestrator."""
        self.agents[agent.name] = agent
        self.logger.info(f"Registered agent: {agent.name}")

    async def run_validation_workflow(self, provider_data: Dict[str, Any],
                                    agent_names: Optional[List[str]] = None) -> Dict[str, AgentResult]:
        """Run validation workflow using specified agents or all registered agents."""
        task_id = str(uuid.uuid4())
        agents_to_run = agent_names or list(self.agents.keys())

        self.logger.info(f"Starting validation workflow {task_id} with agents: {agents_to_run}")

        results = {}
        start_time = datetime.now()

        # Run agents in parallel
        tasks = []
        for agent_name in agents_to_run:
            if agent_name in self.agents:
                agent = self.agents[agent_name]
                task = asyncio.create_task(
                    agent.process(provider_data, f"{task_id}_{agent_name}")
                )
                tasks.append((agent_name, task))

        # Wait for all agents to complete
        for agent_name, task in tasks:
            try:
                result = await task
                results[agent_name] = result
                self.logger.info(f"Agent {agent_name} completed successfully")
            except Exception as e:
                self.logger.error(f"Agent {agent_name} failed with error: {e}")
                # Create error result
                results[agent_name] = AgentResult(
                    agent_name=agent_name,
                    task_id=f"{task_id}_{agent_name}",
                    status="failed",
                    confidence_score=0.0,
                    data={"error": str(e)},
                    sources_used=[],
                    issues_found=[f"Agent execution failed: {e}"],
                    processing_time=0.0,
                    timestamp=datetime.now()
                )

        total_time = (datetime.now() - start_time).total_seconds()
        self.logger.info(f"Validation workflow {task_id} completed in {total_time:.2f}s")

        return results

    def calculate_overall_confidence(self, results: Dict[str, AgentResult]) -> float:
        """Calculate overall confidence score from all agent results."""
        valid_scores = [
            result.confidence_score for result in results.values()
            if result.status != "failed"
        ]

        if not valid_scores:
            return 0.0

        return sum(valid_scores) / len(valid_scores)

    def get_all_issues(self, results: Dict[str, AgentResult]) -> List[str]:
        """Get all issues found by any agent."""
        all_issues = []
        for result in results.values():
            all_issues.extend(result.issues_found)
        return list(set(all_issues))  # Remove duplicates