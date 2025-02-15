import { Card } from "@/components/ui/card"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts"

const data = [
  { month: "Jan", passed: 87, failed: 13, pending: 8 },
  { month: "Feb", passed: 89, failed: 11, pending: 6 },
  { month: "Mar", passed: 91, failed: 9, pending: 5 },
  { month: "Apr", passed: 93, failed: 7, pending: 4 },
  { month: "May", passed: 92, failed: 8, pending: 5 },
  { month: "Jun", passed: 94, failed: 6, pending: 3 },
]

export function ValidationTrendChart() {
  return (
    <Card className="p-6 border border-border">
      <h3 className="text-lg font-semibold mb-4">Validation Trends (Last 6 Months)</h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="oklch(0.92 0 0)" />
          <XAxis dataKey="month" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="passed" stroke="oklch(0.52 0.14 190)" strokeWidth={2} name="Passed" />
          <Line type="monotone" dataKey="failed" stroke="oklch(0.6 0.2 30)" strokeWidth={2} name="Failed" />
          <Line type="monotone" dataKey="pending" stroke="oklch(0.58 0.12 45)" strokeWidth={2} name="Pending" />
        </LineChart>
      </ResponsiveContainer>
    </Card>
  )
}
