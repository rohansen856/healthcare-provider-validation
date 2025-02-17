"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Progress } from "@/components/ui/progress"
import { ArrowRight, Play, Pause, Check, AlertCircle, Plus, RefreshCw } from "lucide-react"

interface WorkflowTemplate {
  id: string
  name: string
  description: string
  steps: number
  duration: string
  usage: number
}

interface WorkflowExecution {
  id: string
  workflowName: string
  provider: string
  startTime: string
  completedSteps: number
  totalSteps: number
  status: "running" | "completed" | "paused" | "failed"
  progress: number
}

const workflows: WorkflowTemplate[] = [
  {
    id: "1",
    name: "Quick Credential Verification",
    description: "Fast-track verification of medical credentials and licenses",
    steps: 3,
    duration: "5-10 min",
    usage: 342,
  },
  {
    id: "2",
    name: "Full Compliance Check",
    description: "Comprehensive validation against all compliance requirements",
    steps: 8,
    duration: "30-45 min",
    usage: 156,
  },
  {
    id: "3",
    name: "Background & References",
    description: "Detailed background check with reference verification",
    steps: 6,
    duration: "20-30 min",
    usage: 98,
  },
  {
    id: "4",
    name: "Malpractice History Scan",
    description: "Scan for malpractice claims and medical board actions",
    steps: 4,
    duration: "10-15 min",
    usage: 287,
  },
  {
    id: "5",
    name: "Insurance Verification",
    description: "Validate current insurance and coverage information",
    steps: 3,
    duration: "8-12 min",
    usage: 204,
  },
  {
    id: "6",
    name: "Custom Workflow Builder",
    description: "Create a custom validation workflow tailored to your needs",
    steps: 0,
    duration: "Variable",
    usage: 45,
  },
]

const executions: WorkflowExecution[] = [
  {
    id: "ex-1",
    workflowName: "Full Compliance Check",
    provider: "Dr. Sarah Johnson",
    startTime: "2 hours ago",
    completedSteps: 7,
    totalSteps: 8,
    status: "running",
    progress: 87,
  },
  {
    id: "ex-2",
    workflowName: "Quick Credential Verification",
    provider: "Dr. Michael Chen",
    startTime: "1 hour ago",
    completedSteps: 3,
    totalSteps: 3,
    status: "completed",
    progress: 100,
  },
  {
    id: "ex-3",
    workflowName: "Background & References",
    provider: "Dr. Emily Rodriguez",
    startTime: "3 hours ago",
    completedSteps: 2,
    totalSteps: 6,
    status: "paused",
    progress: 33,
  },
  {
    id: "ex-4",
    workflowName: "Malpractice History Scan",
    provider: "Dr. James Wilson",
    startTime: "4 hours ago",
    completedSteps: 4,
    totalSteps: 4,
    status: "completed",
    progress: 100,
  },
  {
    id: "ex-5",
    workflowName: "Full Compliance Check",
    provider: "Dr. Lisa Anderson",
    startTime: "6 hours ago",
    completedSteps: 3,
    totalSteps: 8,
    status: "failed",
    progress: 38,
  },
]

export default function WorkflowsPage() {
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null)

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "running":
        return <div className="h-2 w-2 rounded-full bg-blue-500 animate-pulse" />
      case "completed":
        return <Check className="h-4 w-4 text-green-600" />
      case "paused":
        return <Pause className="h-4 w-4 text-amber-600" />
      case "failed":
        return <AlertCircle className="h-4 w-4 text-red-600" />
      default:
        return null
    }
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "running":
        return <Badge className="bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-400">Running</Badge>
      case "completed":
        return <Badge className="bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-400">Completed</Badge>
      case "paused":
        return <Badge className="bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-400">Paused</Badge>
      case "failed":
        return <Badge className="bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-400">Failed</Badge>
      default:
        return <Badge>Unknown</Badge>
    }
  }

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Validation Workflows</h1>
          <p className="mt-2 text-muted-foreground">Automated provider validation and compliance checking workflows</p>
        </div>
        <Button className="gap-2">
          <Plus className="h-4 w-4" />
          Create Workflow
        </Button>
      </div>

      {/* Tabs */}
      <Tabs defaultValue="templates" className="w-full">
        <TabsList className="grid w-full grid-cols-2 md:w-auto">
          <TabsTrigger value="templates">Workflow Templates</TabsTrigger>
          <TabsTrigger value="executions">Active Executions</TabsTrigger>
        </TabsList>

        {/* Templates Tab */}
        <TabsContent value="templates" className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {workflows.map((workflow) => (
              <Card
                key={workflow.id}
                className={`cursor-pointer transition-all hover:shadow-lg ${
                  selectedTemplate === workflow.id ? "ring-2 ring-primary" : ""
                }`}
                onClick={() => setSelectedTemplate(workflow.id)}
              >
                <CardHeader className="pb-3">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1">
                      <CardTitle className="text-base">{workflow.name}</CardTitle>
                      <CardDescription className="mt-1">{workflow.description}</CardDescription>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div className="grid grid-cols-3 gap-2 text-sm">
                      <div>
                        <p className="text-xs text-muted-foreground">Steps</p>
                        <p className="font-semibold text-foreground">{workflow.steps || "Custom"}</p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">Duration</p>
                        <p className="font-semibold text-foreground">{workflow.duration}</p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">Usage</p>
                        <p className="font-semibold text-foreground">{workflow.usage}</p>
                      </div>
                    </div>
                    <Button className="w-full gap-2" variant={selectedTemplate === workflow.id ? "default" : "outline"}>
                      <Play className="h-4 w-4" />
                      Execute Workflow
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>

          {/* Workflow Details */}
          {selectedTemplate && (
            <Card className="mt-6">
              <CardHeader>
                <CardTitle>Workflow Steps</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {[1, 2, 3, 4, 5, 6, 7, 8].map((step, idx) => (
                    <div key={step} className="flex items-center gap-3">
                      <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary/10 text-sm font-semibold text-primary">
                        {step}
                      </div>
                      <div className="flex-1">
                        <p className="text-sm font-medium text-foreground">
                          {
                            [
                              "Credential Verification",
                              "License Status Check",
                              "DEA Registration",
                              "Board Certification",
                              "Malpractice Scan",
                              "Insurance Verification",
                              "Background Check",
                              "Final Review",
                            ][idx]
                          }
                        </p>
                        <p className="text-xs text-muted-foreground">
                          {
                            [
                              "Verify medical credentials",
                              "Check license validity",
                              "Validate DEA registration",
                              "Confirm board certification",
                              "Scan for malpractice claims",
                              "Check insurance status",
                              "Conduct background check",
                              "Review all findings",
                            ][idx]
                          }
                        </p>
                      </div>
                      {idx < 7 && <ArrowRight className="h-4 w-4 text-muted-foreground" />}
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        {/* Executions Tab */}
        <TabsContent value="executions" className="space-y-4">
          {executions.map((execution) => (
            <Card key={execution.id}>
              <CardHeader className="pb-3">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-2">
                      <div className="flex-1">
                        <CardTitle className="text-base">{execution.workflowName}</CardTitle>
                        <CardDescription>
                          {execution.provider} • Started {execution.startTime}
                        </CardDescription>
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    {getStatusIcon(execution.status)}
                    {getStatusBadge(execution.status)}
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div>
                    <div className="flex items-center justify-between text-sm mb-2">
                      <span className="text-muted-foreground">
                        Steps: {execution.completedSteps} of {execution.totalSteps}
                      </span>
                      <span className="font-semibold text-foreground">{execution.progress}%</span>
                    </div>
                    <Progress value={execution.progress} className="h-2" />
                  </div>
                  <div className="flex gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      className="gap-2 bg-transparent"
                      disabled={execution.status === "completed" || execution.status === "failed"}
                    >
                      {execution.status === "running" ? (
                        <>
                          <Pause className="h-4 w-4" />
                          Pause
                        </>
                      ) : (
                        <>
                          <Play className="h-4 w-4" />
                          Resume
                        </>
                      )}
                    </Button>
                    <Button variant="outline" size="sm" className="gap-2 bg-transparent">
                      <RefreshCw className="h-4 w-4" />
                      Retry
                    </Button>
                    <Button variant="ghost" size="sm">
                      View Details
                    </Button>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </TabsContent>
      </Tabs>
    </div>
  )
}
