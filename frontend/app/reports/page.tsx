"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Input } from "@/components/ui/input"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { FileText, Download, Mail, Calendar, Plus, Eye, Trash2, Share2 } from "lucide-react"

interface Report {
  id: string
  name: string
  type: "monthly" | "quarterly" | "annual" | "custom"
  generatedDate: string
  period: string
  status: "completed" | "generating" | "scheduled"
  format: "pdf" | "excel" | "both"
  size: string
  recipients?: number
}

interface ScheduledReport {
  id: string
  name: string
  frequency: "weekly" | "monthly" | "quarterly"
  nextRun: string
  recipients: string[]
  enabled: boolean
}

const reports: Report[] = [
  {
    id: "1",
    name: "November 2024 Compliance Report",
    type: "monthly",
    generatedDate: "2024-11-08 09:30 AM",
    period: "November 1-30, 2024",
    status: "completed",
    format: "both",
    size: "2.4 MB",
    recipients: 12,
  },
  {
    id: "2",
    name: "Q3 2024 Validation Summary",
    type: "quarterly",
    generatedDate: "2024-10-15 02:00 AM",
    period: "July 1 - September 30, 2024",
    status: "completed",
    format: "pdf",
    size: "4.1 MB",
    recipients: 8,
  },
  {
    id: "3",
    name: "October 2024 Compliance Report",
    type: "monthly",
    generatedDate: "2024-10-08 09:30 AM",
    period: "October 1-31, 2024",
    status: "completed",
    format: "both",
    size: "2.3 MB",
    recipients: 12,
  },
  {
    id: "4",
    name: "Provider Onboarding Report",
    type: "custom",
    generatedDate: "2024-11-06 03:15 PM",
    period: "Custom Date Range",
    status: "completed",
    format: "excel",
    size: "1.8 MB",
  },
]

const scheduledReports: ScheduledReport[] = [
  {
    id: "s1",
    name: "Monthly Compliance Report",
    frequency: "monthly",
    nextRun: "2024-12-08",
    recipients: ["compliance@hospital.com", "director@hospital.com"],
    enabled: true,
  },
  {
    id: "s2",
    name: "Quarterly Validation Summary",
    frequency: "quarterly",
    nextRun: "2025-01-15",
    recipients: ["executive@hospital.com", "audit@hospital.com"],
    enabled: true,
  },
  {
    id: "s3",
    name: "Weekly Issues Report",
    frequency: "weekly",
    nextRun: "2024-11-15",
    recipients: ["qa@hospital.com"],
    enabled: false,
  },
]

export default function ReportsPage() {
  const [reportType, setReportType] = useState<string>("monthly")

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "completed":
        return <Badge className="bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-400">Completed</Badge>
      case "generating":
        return <Badge className="bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-400">Generating</Badge>
      case "scheduled":
        return <Badge className="bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-400">Scheduled</Badge>
      default:
        return <Badge>Unknown</Badge>
    }
  }

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Compliance Reports</h1>
          <p className="mt-2 text-muted-foreground">Generate and manage provider validation compliance reports</p>
        </div>
        <Button className="gap-2">
          <Plus className="h-4 w-4" />
          Generate Report
        </Button>
      </div>

      {/* Stats */}
      <div className="grid gap-4 md:grid-cols-3">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Reports Generated</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-foreground">42</div>
            <p className="text-xs text-muted-foreground mt-1">This year</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Scheduled Reports</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-foreground">3</div>
            <p className="text-xs text-muted-foreground mt-1">Active schedules</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Total Recipients</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-foreground">24</div>
            <p className="text-xs text-muted-foreground mt-1">Receiving reports</p>
          </CardContent>
        </Card>
      </div>

      {/* Tabs */}
      <Tabs defaultValue="recent" className="w-full">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="recent">Recent Reports</TabsTrigger>
          <TabsTrigger value="scheduled">Scheduled Reports</TabsTrigger>
          <TabsTrigger value="generate">Generate New</TabsTrigger>
        </TabsList>

        {/* Recent Reports */}
        <TabsContent value="recent" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Recent Reports</CardTitle>
              <CardDescription>Your most recently generated compliance reports</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Report Name</TableHead>
                      <TableHead>Type</TableHead>
                      <TableHead>Period</TableHead>
                      <TableHead>Generated</TableHead>
                      <TableHead>Status</TableHead>
                      <TableHead>Format</TableHead>
                      <TableHead>Size</TableHead>
                      <TableHead className="text-right">Actions</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {reports.map((report) => (
                      <TableRow key={report.id} className="hover:bg-accent/5">
                        <TableCell className="font-medium">
                          <div className="flex items-center gap-2">
                            <FileText className="h-4 w-4 text-muted-foreground" />
                            {report.name}
                          </div>
                        </TableCell>
                        <TableCell>
                          <Badge variant="outline" className="capitalize">
                            {report.type}
                          </Badge>
                        </TableCell>
                        <TableCell className="text-sm">{report.period}</TableCell>
                        <TableCell className="text-sm text-muted-foreground">{report.generatedDate}</TableCell>
                        <TableCell>{getStatusBadge(report.status)}</TableCell>
                        <TableCell className="text-sm">{report.format.toUpperCase()}</TableCell>
                        <TableCell className="text-sm">{report.size}</TableCell>
                        <TableCell>
                          <div className="flex gap-1 justify-end">
                            <Button variant="ghost" size="sm" title="View">
                              <Eye className="h-4 w-4" />
                            </Button>
                            <Button variant="ghost" size="sm" title="Download">
                              <Download className="h-4 w-4" />
                            </Button>
                            <Button variant="ghost" size="sm" title="Share">
                              <Share2 className="h-4 w-4" />
                            </Button>
                          </div>
                        </TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </CardContent>
          </Card>

          {/* Report Archive */}
          <Card>
            <CardHeader>
              <CardTitle>Report Archive</CardTitle>
              <CardDescription>Older reports and historical data</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                {[
                  { name: "September 2024 Compliance Report", date: "2024-09-08" },
                  { name: "August 2024 Compliance Report", date: "2024-08-08" },
                  { name: "Q2 2024 Validation Summary", date: "2024-07-15" },
                  { name: "July 2024 Compliance Report", date: "2024-07-08" },
                ].map((archived, idx) => (
                  <div
                    key={idx}
                    className="flex items-center justify-between p-3 border border-border rounded-lg hover:bg-muted/50 transition-colors"
                  >
                    <div className="flex items-center gap-2">
                      <FileText className="h-4 w-4 text-muted-foreground" />
                      <div>
                        <p className="text-sm font-medium text-foreground">{archived.name}</p>
                        <p className="text-xs text-muted-foreground">{archived.date}</p>
                      </div>
                    </div>
                    <Button variant="ghost" size="sm" className="gap-2">
                      <Download className="h-4 w-4" />
                      Download
                    </Button>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Scheduled Reports */}
        <TabsContent value="scheduled" className="space-y-4">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-3">
              <div>
                <CardTitle>Scheduled Reports</CardTitle>
                <CardDescription>Automatically generated and distributed reports</CardDescription>
              </div>
              <Button className="gap-2">
                <Plus className="h-4 w-4" />
                Create Schedule
              </Button>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {scheduledReports.map((schedule) => (
                  <div key={schedule.id} className="border border-border rounded-lg p-4">
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex-1">
                        <h3 className="font-medium text-foreground">{schedule.name}</h3>
                        <p className="text-sm text-muted-foreground mt-1">
                          Frequency: <span className="font-medium capitalize">{schedule.frequency}</span>
                        </p>
                      </div>
                      <Badge variant={schedule.enabled ? "default" : "outline"}>
                        {schedule.enabled ? "Active" : "Inactive"}
                      </Badge>
                    </div>

                    <div className="space-y-2 mb-4">
                      <div className="flex items-center gap-2 text-sm">
                        <Calendar className="h-4 w-4 text-muted-foreground" />
                        <span className="text-muted-foreground">Next run: {schedule.nextRun}</span>
                      </div>
                      <div className="flex items-center gap-2 text-sm">
                        <Mail className="h-4 w-4 text-muted-foreground" />
                        <span className="text-muted-foreground">{schedule.recipients.length} recipients</span>
                      </div>
                    </div>

                    <div className="flex gap-2 mb-3">
                      {schedule.recipients.slice(0, 2).map((recipient, idx) => (
                        <Badge key={idx} variant="secondary" className="text-xs">
                          {recipient}
                        </Badge>
                      ))}
                      {schedule.recipients.length > 2 && (
                        <Badge variant="secondary" className="text-xs">
                          +{schedule.recipients.length - 2} more
                        </Badge>
                      )}
                    </div>

                    <div className="flex gap-2">
                      <Button variant="outline" size="sm" className="gap-2 bg-transparent">
                        Edit
                      </Button>
                      <Button variant="outline" size="sm" className="gap-2 bg-transparent">
                        <Mail className="h-4 w-4" />
                        Send Now
                      </Button>
                      <Button
                        variant="outline"
                        size="sm"
                        className="gap-2 text-destructive hover:text-destructive bg-transparent"
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Generate New Report */}
        <TabsContent value="generate" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Generate New Report</CardTitle>
              <CardDescription>Create a custom compliance report with your preferred settings</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-6">
                {/* Report Type Selection */}
                <div>
                  <label className="text-sm font-medium text-foreground mb-3 block">Report Type</label>
                  <div className="grid gap-3 md:grid-cols-2">
                    {[
                      { value: "monthly", label: "Monthly Report", description: "Last 30 days" },
                      { value: "quarterly", label: "Quarterly Report", description: "Last 3 months" },
                      { value: "annual", label: "Annual Report", description: "Last 12 months" },
                      { value: "custom", label: "Custom Date Range", description: "Select dates" },
                    ].map((type) => (
                      <button
                        key={type.value}
                        onClick={() => setReportType(type.value)}
                        className={`p-3 border rounded-lg text-left transition-all ${
                          reportType === type.value
                            ? "border-primary bg-primary/10"
                            : "border-border hover:border-primary/50"
                        }`}
                      >
                        <p className="font-medium text-foreground">{type.label}</p>
                        <p className="text-xs text-muted-foreground">{type.description}</p>
                      </button>
                    ))}
                  </div>
                </div>

                {/* Date Range (if custom selected) */}
                {reportType === "custom" && (
                  <div className="space-y-3">
                    <label className="text-sm font-medium text-foreground">Date Range</label>
                    <div className="grid gap-2 md:grid-cols-2">
                      <div>
                        <label className="text-xs text-muted-foreground mb-1 block">From</label>
                        <Input type="date" />
                      </div>
                      <div>
                        <label className="text-xs text-muted-foreground mb-1 block">To</label>
                        <Input type="date" />
                      </div>
                    </div>
                  </div>
                )}

                {/* Report Contents */}
                <div>
                  <label className="text-sm font-medium text-foreground mb-3 block">Report Contents</label>
                  <div className="space-y-2">
                    {[
                      { id: "summary", label: "Executive Summary" },
                      { id: "metrics", label: "Key Metrics" },
                      { id: "validation", label: "Validation Results" },
                      { id: "issues", label: "Issues & Recommendations" },
                      { id: "specialty", label: "Specialty Breakdown" },
                    ].map((item) => (
                      <label key={item.id} className="flex items-center gap-2 cursor-pointer">
                        <input type="checkbox" defaultChecked className="rounded" />
                        <span className="text-sm text-foreground">{item.label}</span>
                      </label>
                    ))}
                  </div>
                </div>

                {/* Export Format */}
                <div>
                  <label className="text-sm font-medium text-foreground mb-3 block">Export Format</label>
                  <Select defaultValue="pdf">
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="pdf">PDF Document</SelectItem>
                      <SelectItem value="excel">Excel Spreadsheet</SelectItem>
                      <SelectItem value="both">Both PDF & Excel</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                {/* Distribution */}
                <div>
                  <label className="text-sm font-medium text-foreground mb-2 block">Email Recipients (Optional)</label>
                  <Input placeholder="Enter email addresses separated by commas" />
                  <p className="text-xs text-muted-foreground mt-1">Recipients will receive the report via email</p>
                </div>

                {/* Generate Button */}
                <div className="flex gap-2 pt-4">
                  <Button className="gap-2">
                    <FileText className="h-4 w-4" />
                    Generate Report
                  </Button>
                  <Button variant="outline">Save as Template</Button>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  )
}
