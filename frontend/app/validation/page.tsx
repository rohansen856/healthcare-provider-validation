"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Play, Pause } from "lucide-react"

const workflows = [
  {
    id: 1,
    name: "Primary Credential Verification",
    description: "Validates provider licenses and credentials against state boards",
    status: "active",
    providers: 2847,
    successRate: 96.2,
    lastRun: "2025-01-18 14:30",
  },
  {
    id: 2,
    name: "Network Compliance Check",
    description: "Ensures providers meet network-specific requirements",
    status: "active",
    providers: 2580,
    successRate: 94.8,
    lastRun: "2025-01-18 13:15",
  },
  {
    id: 3,
    name: "Insurance Verification",
    description: "Validates provider insurance and liability coverage",
    status: "paused",
    providers: 2100,
    successRate: 91.5,
    lastRun: "2025-01-17 09:00",
  },
  {
    id: 4,
    name: "Sanctioning List Review",
    description: "Cross-references against federal and state sanctions lists",
    status: "active",
    providers: 2847,
    successRate: 99.8,
    lastRun: "2025-01-18 12:00",
  },
  {
    id: 5,
    name: "Demographics Update",
    description: "Refreshes provider demographic and contact information",
    status: "paused",
    providers: 2580,
    successRate: 98.1,
    lastRun: "2025-01-16 16:45",
  },
]

export default function ValidationPage() {
  return (
    <div className="space-y-6 p-6">
      {/* Page Header */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Validation Workflows</h1>
        <p className="mt-2 text-muted-foreground">Manage and monitor automated validation processes</p>
      </div>

      {/* Workflows Grid */}
      <div className="space-y-4">
        {workflows.map((workflow) => (
          <Card key={workflow.id} className="hover:shadow-md transition-shadow">
            <CardContent className="pt-6">
              <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                {/* Left Content */}
                <div className="flex-1">
                  <div className="flex items-start gap-3">
                    <div
                      className={`w-3 h-3 rounded-full mt-1.5 ${workflow.status === "active" ? "bg-green-500" : "bg-gray-400"}`}
                    />
                    <div>
                      <h3 className="font-semibold text-lg text-foreground">{workflow.name}</h3>
                      <p className="text-sm text-muted-foreground mt-1">{workflow.description}</p>
                    </div>
                  </div>
                </div>

                {/* Metrics */}
                <div className="flex flex-col gap-3 md:flex-row md:items-center md:gap-6 md:flex-shrink-0">
                  <div className="text-sm">
                    <p className="text-muted-foreground">Providers</p>
                    <p className="font-semibold text-foreground">{workflow.providers.toLocaleString()}</p>
                  </div>
                  <div className="text-sm">
                    <p className="text-muted-foreground">Success Rate</p>
                    <p className="font-semibold text-foreground">{workflow.successRate}%</p>
                  </div>
                  <div className="text-sm">
                    <p className="text-muted-foreground">Last Run</p>
                    <p className="font-semibold text-foreground text-xs">{workflow.lastRun}</p>
                  </div>

                  <div className="flex gap-2">
                    <Button size="sm" variant={workflow.status === "active" ? "default" : "outline"}>
                      {workflow.status === "active" ? (
                        <>
                          <Pause size={16} className="mr-1" />
                          Pause
                        </>
                      ) : (
                        <>
                          <Play size={16} className="mr-1" />
                          Resume
                        </>
                      )}
                    </Button>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Active Workflows</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-foreground">3</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Avg Success Rate</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-foreground">96.1%</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Providers Validated</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-foreground">2,847</div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
