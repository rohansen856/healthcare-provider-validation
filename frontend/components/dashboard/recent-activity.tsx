import { Card } from "@/components/ui/card"
import { CheckCircle, AlertCircle, Clock } from "lucide-react"

const activities = [
  {
    id: 1,
    type: "completed",
    title: "Provider validation completed",
    description: "St. Mary's Medical Center",
    time: "2 hours ago",
    icon: CheckCircle,
  },
  {
    id: 2,
    type: "alert",
    title: "Compliance issue detected",
    description: "Lincoln Healthcare Network",
    time: "4 hours ago",
    icon: AlertCircle,
  },
  {
    id: 3,
    type: "pending",
    title: "Validation in progress",
    description: "City General Hospital",
    time: "6 hours ago",
    icon: Clock,
  },
  {
    id: 4,
    type: "completed",
    title: "Provider updated",
    description: "Cardinal Health Systems",
    time: "1 day ago",
    icon: CheckCircle,
  },
]

export function RecentActivity() {
  return (
    <Card className="p-6 border border-border">
      <h3 className="text-lg font-semibold mb-4">Recent Activity</h3>
      <div className="space-y-4">
        {activities.map((activity) => {
          const Icon = activity.icon
          return (
            <div
              key={activity.id}
              className="flex gap-4 items-start pb-4 border-b border-border last:border-0 last:pb-0"
            >
              <Icon
                size={20}
                className={
                  activity.type === "completed"
                    ? "text-green-600 mt-0.5"
                    : activity.type === "alert"
                      ? "text-red-600 mt-0.5"
                      : "text-yellow-600 mt-0.5"
                }
              />
              <div className="flex-1 min-w-0">
                <p className="font-medium text-sm">{activity.title}</p>
                <p className="text-xs text-muted-foreground">{activity.description}</p>
                <p className="text-xs text-muted-foreground mt-1">{activity.time}</p>
              </div>
            </div>
          )
        })}
      </div>
    </Card>
  )
}
