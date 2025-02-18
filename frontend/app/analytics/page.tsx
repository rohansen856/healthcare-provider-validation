"use client"

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts"
import { Download, TrendingUp, TrendingDown } from "lucide-react"

export default function AnalyticsPage() {
  // Time series data for quality trends
  const qualityTrendData = [
    { date: "Jun 1", overall: 88, credentials: 92, compliance: 85, documentation: 87 },
    { date: "Jun 8", overall: 89, credentials: 93, compliance: 86, documentation: 88 },
    { date: "Jun 15", overall: 91, credentials: 94, compliance: 88, documentation: 90 },
    { date: "Jun 22", overall: 92, credentials: 95, compliance: 90, documentation: 91 },
    { date: "Jun 29", overall: 93, credentials: 95, compliance: 92, documentation: 92 },
    { date: "Jul 6", overall: 94, credentials: 96, compliance: 93, documentation: 93 },
  ]

  // Provider comparison data
  const comparisonData = [
    { specialty: "Cardiology", avgCompliance: 96, providers: 28, passRate: 95 },
    { specialty: "Neurology", avgCompliance: 91, providers: 15, passRate: 87 },
    { specialty: "Pediatrics", avgCompliance: 98, providers: 22, passRate: 100 },
    { specialty: "Orthopedics", avgCompliance: 89, providers: 18, passRate: 83 },
    { specialty: "Dermatology", avgCompliance: 94, providers: 12, passRate: 92 },
    { specialty: "Ophthalmology", avgCompliance: 97, providers: 10, passRate: 98 },
  ]

  // Validation speed data
  const validationSpeedData = [
    { date: "Jul 1", avgTime: 18, successRate: 94 },
    { date: "Jul 2", avgTime: 16, successRate: 95 },
    { date: "Jul 3", avgTime: 15, successRate: 96 },
    { date: "Jul 4", avgTime: 17, successRate: 94 },
    { date: "Jul 5", avgTime: 14, successRate: 97 },
    { date: "Jul 6", avgTime: 13, successRate: 98 },
    { date: "Jul 7", avgTime: 12, successRate: 99 },
  ]

  // Issue distribution
  const issueData = [
    { category: "Incomplete Credentials", count: 45, percentage: 28 },
    { category: "Missing Documentation", count: 38, percentage: 24 },
    { category: "License Expiration", count: 25, percentage: 15 },
    { category: "Malpractice History", count: 20, percentage: 12 },
    { category: "Coverage Gaps", count: 31, percentage: 21 },
  ]

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Quality Analytics</h1>
          <p className="mt-2 text-muted-foreground">
            In-depth analysis of provider validation and compliance quality metrics
          </p>
        </div>
        <Button variant="outline" className="gap-2 bg-transparent">
          <Download className="h-4 w-4" />
          Export Report
        </Button>
      </div>

      {/* KPI Cards */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Overall Quality Score</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-end justify-between">
              <div>
                <div className="text-3xl font-bold text-foreground">94%</div>
                <p className="text-xs text-muted-foreground mt-1">+2% from last month</p>
              </div>
              <TrendingUp className="h-5 w-5 text-green-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Avg Validation Time</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-end justify-between">
              <div>
                <div className="text-3xl font-bold text-foreground">12.3m</div>
                <p className="text-xs text-muted-foreground mt-1">-3.7 min this week</p>
              </div>
              <TrendingDown className="h-5 w-5 text-green-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">First Pass Rate</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-end justify-between">
              <div>
                <div className="text-3xl font-bold text-foreground">89%</div>
                <p className="text-xs text-muted-foreground mt-1">+5% from last month</p>
              </div>
              <TrendingUp className="h-5 w-5 text-green-600" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Issue Detection Rate</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-end justify-between">
              <div>
                <div className="text-3xl font-bold text-foreground">11%</div>
                <p className="text-xs text-muted-foreground mt-1">-2% from last month</p>
              </div>
              <TrendingDown className="h-5 w-5 text-green-600" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Tabs */}
      <Tabs defaultValue="quality-trends" className="w-full">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="quality-trends">Quality Trends</TabsTrigger>
          <TabsTrigger value="specialty-comparison">By Specialty</TabsTrigger>
          <TabsTrigger value="issues">Issue Analysis</TabsTrigger>
        </TabsList>

        {/* Quality Trends */}
        <TabsContent value="quality-trends" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Quality Score Trends</CardTitle>
              <CardDescription>Provider quality metrics over the past 6 weeks</CardDescription>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={350}>
                <AreaChart data={qualityTrendData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                  <XAxis dataKey="date" stroke="var(--color-muted-foreground)" />
                  <YAxis stroke="var(--color-muted-foreground)" />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "var(--color-card)",
                      border: "1px solid var(--color-border)",
                      borderRadius: "var(--radius)",
                    }}
                  />
                  <Legend />
                  <Area
                    type="monotone"
                    dataKey="overall"
                    stackId="1"
                    stroke="var(--color-chart-1)"
                    fill="var(--color-chart-1)"
                    name="Overall"
                  />
                  <Area
                    type="monotone"
                    dataKey="credentials"
                    stackId="2"
                    stroke="var(--color-chart-2)"
                    fill="var(--color-chart-2)"
                    name="Credentials"
                  />
                  <Area
                    type="monotone"
                    dataKey="compliance"
                    stackId="3"
                    stroke="var(--color-chart-3)"
                    fill="var(--color-chart-3)"
                    name="Compliance"
                  />
                  <Area
                    type="monotone"
                    dataKey="documentation"
                    stackId="4"
                    stroke="var(--color-chart-4)"
                    fill="var(--color-chart-4)"
                    name="Documentation"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Validation Performance</CardTitle>
              <CardDescription>Processing time vs. success rate correlation</CardDescription>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={350}>
                <LineChart data={validationSpeedData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                  <XAxis dataKey="date" stroke="var(--color-muted-foreground)" />
                  <YAxis yAxisId="left" stroke="var(--color-muted-foreground)" />
                  <YAxis yAxisId="right" orientation="right" stroke="var(--color-muted-foreground)" />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "var(--color-card)",
                      border: "1px solid var(--color-border)",
                      borderRadius: "var(--radius)",
                    }}
                  />
                  <Legend />
                  <Line
                    yAxisId="left"
                    type="monotone"
                    dataKey="avgTime"
                    stroke="var(--color-chart-1)"
                    name="Avg Time (min)"
                    strokeWidth={2}
                  />
                  <Line
                    yAxisId="right"
                    type="monotone"
                    dataKey="successRate"
                    stroke="var(--color-chart-2)"
                    name="Success Rate (%)"
                    strokeWidth={2}
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Specialty Comparison */}
        <TabsContent value="specialty-comparison" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Compliance by Specialty</CardTitle>
              <CardDescription>Average compliance scores and pass rates by medical specialty</CardDescription>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={350}>
                <BarChart data={comparisonData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                  <XAxis
                    dataKey="specialty"
                    stroke="var(--color-muted-foreground)"
                    angle={-45}
                    textAnchor="end"
                    height={80}
                  />
                  <YAxis stroke="var(--color-muted-foreground)" />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "var(--color-card)",
                      border: "1px solid var(--color-border)",
                      borderRadius: "var(--radius)",
                    }}
                  />
                  <Legend />
                  <Bar dataKey="avgCompliance" fill="var(--color-chart-1)" name="Avg Compliance %" />
                  <Bar dataKey="passRate" fill="var(--color-chart-2)" name="Pass Rate %" />
                </BarChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>

          <div className="grid gap-4 md:grid-cols-2">
            {comparisonData.map((spec) => (
              <Card key={spec.specialty}>
                <CardHeader className="pb-3">
                  <div className="flex items-center justify-between">
                    <CardTitle className="text-base">{spec.specialty}</CardTitle>
                    <Badge variant="outline">{spec.providers} providers</Badge>
                  </div>
                </CardHeader>
                <CardContent className="space-y-2">
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-muted-foreground">Avg Compliance</span>
                      <span className="font-semibold text-foreground">{spec.avgCompliance}%</span>
                    </div>
                    <div className="w-full bg-muted rounded h-2">
                      <div className="h-full rounded bg-green-500" style={{ width: `${spec.avgCompliance}%` }} />
                    </div>
                  </div>
                  <div>
                    <div className="flex justify-between text-sm mb-1">
                      <span className="text-muted-foreground">Pass Rate</span>
                      <span className="font-semibold text-foreground">{spec.passRate}%</span>
                    </div>
                    <div className="w-full bg-muted rounded h-2">
                      <div className="h-full rounded bg-blue-500" style={{ width: `${spec.passRate}%` }} />
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </TabsContent>

        {/* Issue Analysis */}
        <TabsContent value="issues" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Issue Distribution</CardTitle>
              <CardDescription>Breakdown of validation issues encountered this month</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {issueData.map((issue, idx) => (
                  <div key={idx}>
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-foreground">{issue.category}</span>
                      <div className="flex items-center gap-2">
                        <Badge variant="secondary">{issue.count} issues</Badge>
                        <span className="text-sm text-muted-foreground">{issue.percentage}%</span>
                      </div>
                    </div>
                    <div className="w-full bg-muted rounded h-3">
                      <div
                        className={`h-full rounded ${
                          idx === 0
                            ? "bg-red-500"
                            : idx === 1
                              ? "bg-amber-500"
                              : idx === 2
                                ? "bg-orange-500"
                                : idx === 3
                                  ? "bg-rose-500"
                                  : "bg-pink-500"
                        }`}
                        style={{ width: `${issue.percentage}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="grid gap-4 md:grid-cols-2">
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Top Issues</CardTitle>
                <CardDescription>Most common validation issues</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {issueData
                    .sort((a, b) => b.count - a.count)
                    .map((issue) => (
                      <div key={issue.category} className="flex items-center justify-between p-2 rounded bg-muted/50">
                        <span className="text-sm text-foreground">{issue.category}</span>
                        <Badge variant="outline">{issue.count}</Badge>
                      </div>
                    ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-base">Recommendations</CardTitle>
                <CardDescription>Suggested improvements</CardDescription>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2 text-sm">
                  <li className="flex gap-2">
                    <span className="text-primary font-bold">1.</span>
                    <span className="text-foreground">
                      Enhance credential verification process to reduce incomplete submissions
                    </span>
                  </li>
                  <li className="flex gap-2">
                    <span className="text-primary font-bold">2.</span>
                    <span className="text-foreground">Implement automated documentation reminders for providers</span>
                  </li>
                  <li className="flex gap-2">
                    <span className="text-primary font-bold">3.</span>
                    <span className="text-foreground">Add license expiration tracking and alerts</span>
                  </li>
                  <li className="flex gap-2">
                    <span className="text-primary font-bold">4.</span>
                    <span className="text-foreground">Expand malpractice history database integrations</span>
                  </li>
                </ul>
              </CardContent>
            </Card>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}
