import { Card } from "@/components/ui/card"
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from "recharts"

const data = [
  { name: "Compliant", value: 2350, color: "#4ade80" },
  { name: "Under Review", value: 380, color: "#f59e0b" },
  { name: "Non-Compliant", value: 117, color: "#ef4444" },
]

export function ProviderStatusChart() {
  return (
    <Card className="p-6 border border-border">
      <h3 className="text-lg font-semibold mb-4">Provider Status Distribution</h3>
      <ResponsiveContainer width="100%" height={250}>
        <PieChart>
          <Pie data={data} cx="50%" cy="50%" innerRadius={60} outerRadius={100} paddingAngle={2} dataKey="value">
            {data.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={entry.color} />
            ))}
          </Pie>
          <Tooltip />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </Card>
  )
}
