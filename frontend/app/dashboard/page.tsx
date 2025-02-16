"use client"

import type React from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { AlertCircle, CheckCircle2, Clock, TrendingUp, Users } from "lucide-react"
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts"

export default function DashboardPage() {
  const stats = [
    {
      title: "Total Providers",
      value: "1,284",
      change: "+12% from last month",
      icon: CheckCircle2,
      color: "bg-blue-50 dark:bg-blue-950",
      iconColor: "text-blue-600 dark:text-blue-400",
    },
    {
      title: "Active Validations",
      value: "342",
      change: "In progress",
      icon: Clock,
      color: "bg-amber-50 dark:bg-amber-950",
      iconColor: "text-amber-600 dark:text-amber-400",
    },
    {
      title: "Compliance Rate",
      value: "94.2%",
      change: "+2.3% from last period",
      icon: TrendingUp,
      color: "bg-green-50 dark:bg-green-950",
      iconColor: "text-green-600 dark:text-green-400",
    },
    {
      title: "Issues Found",
      value: "28",
      change: "Pending review",
      icon: AlertCircle,
      color: "bg-red-50 dark:bg-red-950",
      iconColor: "text-red-600 dark:text-red-400",
    },
  ]

  // Chart data
  const validationTrendData = [
    { month: "Jan", passed: 240, failed: 24, pending: 16 },
    { month: "Feb", passed: 280, failed: 22, pending: 14 },
    { month: "Mar", passed: 320, failed: 18, pending: 12 },
    { month: "Apr", passed: 350, failed: 16, pending: 10 },
    { month: "May", passed: 380, failed: 14, pending: 8 },
    { month: "Jun", passed: 420, failed: 12, pending: 6 },
  ]

  const complianceData = [
    { name: "Compliant", value: 1210, fill: "var(--color-chart-1)" },
    { name: "Non-Compliant", value: 56, fill: "var(--color-chart-4)" },
    { name: "Pending Review", value: 18, fill: "var(--color-chart-3)" },
  ]

  const validationStatusData = [
    { name: "Approved", value: 842, color: "#10b981" },
    { name: "Requires Changes", value: 284, color: "#f59e0b" },
    { name: "Rejected", value: 76, color: "#ef4444" },
    { name: "In Review", value: 82, color: "#3b82f6" },
  ]

  const recentActivity = [
    { id: 1001, name: "Dr. Sarah Johnson", status: "Approved", date: "2 hours ago", type: "validation" },
    { id: 1002, name: "Dr. Michael Chen", status: "Requires Changes", date: "4 hours ago", type: "warning" },
    { id: 1003, name: "Dr. Emily Rodriguez", status: "Approved", date: "6 hours ago", type: "validation" },
    { id: 1004, name: "Dr. James Wilson", status: "In Review", date: "8 hours ago", type: "pending" },
    { id: 1005, name: "Dr. Lisa Anderson", status: "Approved", date: "10 hours ago", type: "validation" },
  ]

  const getStatusColor = (status: string) => {
    switch (status) {
      case "Approved":
        return "bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-400"
      case "Requires Changes":
        return "bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-400"
      case "Rejected":
        return "bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-400"
      case "In Review":
        return "bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-400"
      default:
        return "bg-gray-100 text-gray-800"
    }
  }

  return (
    <div className="space-y-8 p-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Welcome back</h1>
        <p className="mt-2 text-muted-foreground">Here's an overview of your provider validation metrics</p>
      </div>

      {/* Stats Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat, idx) => {
          const Icon = stat.icon
          return (
            <Card key={idx} className="overflow-hidden">
              <CardHeader className="flex flex-row items-start justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">{stat.title}</CardTitle>
                <div className={`rounded-lg p-2 ${stat.color}`}>
                  <Icon className={`h-4 w-4 ${stat.iconColor}`} />
                </div>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-foreground">{stat.value}</div>
                <p className="text-xs text-muted-foreground">{stat.change}</p>
              </CardContent>
            </Card>
          )
        })}
      </div>

      {/* Charts Row 1 */}
      <div className="grid gap-4 lg:grid-cols-3">
        {/* Validation Trend */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Validation Trends</CardTitle>
            <CardDescription>Provider validation results over time</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={validationTrendData}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                <XAxis dataKey="month" stroke="var(--color-muted-foreground)" />
                <YAxis stroke="var(--color-muted-foreground)" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "var(--color-card)",
                    border: "1px solid var(--color-border)",
                    borderRadius: "var(--radius)",
                  }}
                  cursor={{ fill: "var(--color-accent)/10" }}
                />
                <Legend />
                <Bar dataKey="passed" stackId="a" fill="var(--color-chart-1)" name="Passed" />
                <Bar dataKey="failed" stackId="a" fill="var(--color-chart-4)" name="Failed" />
                <Bar dataKey="pending" stackId="a" fill="var(--color-chart-3)" name="Pending" />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Compliance Overview */}
        <Card>
          <CardHeader>
            <CardTitle>Compliance Overview</CardTitle>
            <CardDescription>Status distribution</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={complianceData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={(entry) => `${entry.name}: ${entry.value}`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {complianceData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.fill} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: "var(--color-card)",
                    border: "1px solid var(--color-border)",
                    borderRadius: "var(--radius)",
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Charts Row 2 */}
      <div className="grid gap-4 lg:grid-cols-3">
        {/* Validation Status Distribution */}
        <Card>
          <CardHeader>
            <CardTitle>Validation Status</CardTitle>
            <CardDescription>Current distribution</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {validationStatusData.map((item, idx) => (
                <div key={idx}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-sm font-medium text-foreground">{item.name}</span>
                    <span className="text-sm text-muted-foreground">{item.value}</span>
                  </div>
                  <Progress
                    value={(item.value / 1284) * 100}
                    className="h-2"
                    style={
                      {
                        backgroundColor: "var(--color-muted)",
                      } as React.CSSProperties
                    }
                  />
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Recent Activity */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
            <CardDescription>Latest provider validations and updates</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {recentActivity.map((activity) => (
                <div
                  key={activity.id}
                  className="flex items-center justify-between border-b border-border pb-3 last:border-0"
                >
                  <div className="flex items-center gap-3 flex-1">
                    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-accent/10">
                      <Users className="h-4 w-4 text-accent" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-foreground">{activity.name}</p>
                      <p className="text-xs text-muted-foreground">{activity.date}</p>
                    </div>
                  </div>
                  <Badge className={getStatusColor(activity.status)}>{activity.status}</Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* System Status */}
      <Card>
        <CardHeader>
          <CardTitle>System Status</CardTitle>
          <CardDescription>Service health and performance metrics</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-6 md:grid-cols-3">
            {[
              { name: "Database", status: "Operational", uptime: "99.98%" },
              { name: "Validation Engine", status: "Operational", uptime: "99.95%" },
              { name: "API Gateway", status: "Operational", uptime: "99.99%" },
            ].map((service, idx) => (
              <div key={idx} className="space-y-2 border-r border-border last:border-0 pr-4 last:pr-0">
                <div className="flex items-center gap-2">
                  <div className="h-2 w-2 rounded-full bg-green-500" />
                  <span className="text-sm font-medium text-foreground">{service.name}</span>
                </div>
                <p className="text-xs text-muted-foreground">{service.status}</p>
                <p className="text-sm font-semibold text-foreground">{service.uptime}</p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
