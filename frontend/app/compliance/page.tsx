"use client"

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Download, FileText, CheckCircle, AlertTriangle, Clock } from "lucide-react"

const reports = [
  {
    id: 1,
    name: "HIPAA Compliance Report",
    description: "Comprehensive HIPAA compliance assessment",
    status: "complete",
    generated: "2025-01-18",
    issues: 0,
  },
  {
    id: 2,
    name: "Provider Credentialing Status",
    description: "Current credentialing status for all active providers",
    status: "complete",
    generated: "2025-01-17",
    issues: 12,
  },
  {
    id: 3,
    name: "Sanctioning List Audit",
    description: "Monthly audit against federal and state sanctions lists",
    status: "complete",
    generated: "2025-01-16",
    issues: 0,
  },
  {
    id: 4,
    name: "Data Quality Assessment",
    description: "Evaluation of provider data quality metrics",
    status: "generating",
    generated: "2025-01-18 (in progress)",
    issues: null,
  },
  {
    id: 5,
    name: "Compliance Trends",
    description: "Historical compliance performance over time",
    status: "complete",
    generated: "2025-01-15",
    issues: 3,
  },
]

export default function CompliancePage() {
  return (
    <div className="space-y-6 p-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Compliance Reports</h1>
          <p className="mt-2 text-muted-foreground">Review and manage compliance documentation</p>
        </div>
        <Button className="gap-2">
          <Download size={18} />
          Export All
        </Button>
      </div>

      {/* Compliance Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Overall Compliance</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-start justify-between">
              <div>
                <p className="text-4xl font-bold text-foreground">92.4%</p>
              </div>
              <CheckCircle size={32} className="text-green-600" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Active Issues</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-start justify-between">
              <div>
                <p className="text-4xl font-bold text-foreground">15</p>
              </div>
              <AlertTriangle size={32} className="text-yellow-600" />
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Last Audit</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-start justify-between">
              <div>
                <p className="text-lg font-bold text-foreground">Jan 18, 2025</p>
              </div>
              <Clock size={32} className="text-blue-600" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Reports List */}
      <div className="space-y-3">
        {reports.map((report) => (
          <Card key={report.id} className="hover:shadow-md transition-shadow">
            <CardContent className="pt-6">
              <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                {/* Left Content */}
                <div className="flex items-start gap-4 flex-1">
                  <FileText size={24} className="text-primary mt-0.5" />
                  <div>
                    <h3 className="font-semibold text-lg text-foreground">{report.name}</h3>
                    <p className="text-sm text-muted-foreground mt-1">{report.description}</p>
                  </div>
                </div>

                {/* Right Content */}
                <div className="flex flex-col gap-3 md:flex-row md:items-center md:gap-6 md:flex-shrink-0">
                  <div className="text-sm">
                    <p className="text-muted-foreground">Generated</p>
                    <p className="font-semibold text-foreground">{report.generated}</p>
                  </div>

                  {report.issues !== null && (
                    <div className="text-sm">
                      <p className="text-muted-foreground">Issues</p>
                      <p className={`font-semibold ${report.issues > 0 ? "text-yellow-600" : "text-green-600"}`}>
                        {report.issues}
                      </p>
                    </div>
                  )}

                  {/* Status Badge */}
                  <div
                    className={`px-3 py-1 rounded-full text-xs font-medium ${
                      report.status === "complete"
                        ? "bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-400"
                        : "bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-400"
                    }`}
                  >
                    {report.status === "complete" ? "Complete" : "Generating"}
                  </div>

                  {/* Actions */}
                  <Button size="sm" variant="outline" disabled={report.status !== "complete"}>
                    <Download size={16} className="mr-1" />
                    Download
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  )
}
