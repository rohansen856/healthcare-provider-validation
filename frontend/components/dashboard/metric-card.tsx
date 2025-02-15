import { Card } from "@/components/ui/card"
import { TrendingUp, TrendingDown, Users, CheckCircle, Award, AlertCircle } from "lucide-react"

interface MetricCardProps {
  title: string
  value: string
  change: string
  trend: "up" | "down"
  icon: "users" | "check" | "award" | "alert"
}

export function MetricCard({ title, value, change, trend, icon }: MetricCardProps) {
  const iconMap = {
    users: Users,
    check: CheckCircle,
    award: Award,
    alert: AlertCircle,
  }

  const Icon = iconMap[icon]

  return (
    <Card className="p-6 border border-border hover:border-primary/30 transition-colors">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-sm font-medium text-muted-foreground">{title}</p>
          <h3 className="text-3xl font-bold mt-2">{value}</h3>
          <p
            className={`text-sm font-medium mt-2 flex items-center gap-1 ${
              trend === "up" ? "text-green-600" : "text-green-600"
            }`}
          >
            {trend === "up" ? <TrendingUp size={16} /> : <TrendingDown size={16} />}
            {change}
          </p>
        </div>
        <div className="bg-primary/10 p-3 rounded-lg">
          <Icon size={24} className="text-primary" />
        </div>
      </div>
    </Card>
  )
}
