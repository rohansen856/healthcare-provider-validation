import { Card } from "@/components/ui/card"
import { AlertTriangle, AlertCircle } from "lucide-react"

const alerts = [
  {
    id: 1,
    severity: "high",
    title: "Critical Issues",
    count: 3,
    description: "Immediate action required",
  },
  {
    id: 2,
    severity: "medium",
    title: "Warnings",
    count: 12,
    description: "Review recommended",
  },
]

export function AlertsPanel() {
  return (
    <Card className="p-6 border border-border">
      <h3 className="text-lg font-semibold mb-4">Active Alerts</h3>
      <div className="space-y-3">
        {alerts.map((alert) => (
          <div
            key={alert.id}
            className={`p-3 rounded-lg border ${
              alert.severity === "high"
                ? "bg-red-50 border-red-200 dark:bg-red-900/10 dark:border-red-800"
                : "bg-yellow-50 border-yellow-200 dark:bg-yellow-900/10 dark:border-yellow-800"
            }`}
          >
            <div className="flex items-start gap-2">
              {alert.severity === "high" ? (
                <AlertTriangle size={16} className="text-red-600 mt-0.5" />
              ) : (
                <AlertCircle size={16} className="text-yellow-600 mt-0.5" />
              )}
              <div className="flex-1">
                <p className="font-medium text-sm">{alert.title}</p>
                <p className="text-xs text-muted-foreground">
                  {alert.count} {alert.severity === "high" ? "critical" : "warning"} issue{alert.count !== 1 ? "s" : ""}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </Card>
  )
}
