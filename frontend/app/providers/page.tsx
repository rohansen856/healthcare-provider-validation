"use client"

import { useState, useMemo } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Checkbox } from "@/components/ui/checkbox"
import { Search, Plus, Download } from "lucide-react"

interface Provider {
  id: string
  name: string
  npi: string
  specialty: string
  status: "approved" | "pending" | "rejected" | "changes-required"
  compliance: number
  joinDate: string
  lastValidation: string
}

const mockProviders: Provider[] = [
  {
    id: "1001",
    name: "Dr. Sarah Johnson",
    npi: "1234567890",
    specialty: "Cardiology",
    status: "approved",
    compliance: 100,
    joinDate: "2023-01-15",
    lastValidation: "2024-11-08",
  },
  {
    id: "1002",
    name: "Dr. Michael Chen",
    npi: "1234567891",
    specialty: "Neurology",
    status: "changes-required",
    compliance: 85,
    joinDate: "2023-03-20",
    lastValidation: "2024-11-06",
  },
  {
    id: "1003",
    name: "Dr. Emily Rodriguez",
    npi: "1234567892",
    specialty: "Pediatrics",
    status: "approved",
    compliance: 98,
    joinDate: "2023-02-10",
    lastValidation: "2024-11-08",
  },
  {
    id: "1004",
    name: "Dr. James Wilson",
    npi: "1234567893",
    specialty: "Orthopedics",
    status: "pending",
    compliance: 75,
    joinDate: "2024-09-05",
    lastValidation: "2024-11-07",
  },
  {
    id: "1005",
    name: "Dr. Lisa Anderson",
    npi: "1234567894",
    specialty: "Dermatology",
    status: "approved",
    compliance: 100,
    joinDate: "2023-04-12",
    lastValidation: "2024-11-08",
  },
  {
    id: "1006",
    name: "Dr. Robert Taylor",
    npi: "1234567895",
    specialty: "Ophthalmology",
    status: "approved",
    compliance: 96,
    joinDate: "2023-05-18",
    lastValidation: "2024-11-05",
  },
  {
    id: "1007",
    name: "Dr. Jennifer Martinez",
    npi: "1234567896",
    specialty: "Psychiatry",
    status: "rejected",
    compliance: 45,
    joinDate: "2024-08-01",
    lastValidation: "2024-11-04",
  },
  {
    id: "1008",
    name: "Dr. Christopher Lee",
    npi: "1234567897",
    specialty: "Oncology",
    status: "approved",
    compliance: 99,
    joinDate: "2023-06-22",
    lastValidation: "2024-11-08",
  },
]

export default function ProvidersPage() {
  const [search, setSearch] = useState("")
  const [statusFilter, setStatusFilter] = useState<string>("all")
  const [specialtyFilter, setSpecialtyFilter] = useState<string>("all")
  const [selectedProviders, setSelectedProviders] = useState<string[]>([])

  const specialties = Array.from(new Set(mockProviders.map((p) => p.specialty))).sort()

  const filteredProviders = useMemo(() => {
    return mockProviders.filter((provider) => {
      const matchesSearch = provider.name.toLowerCase().includes(search.toLowerCase()) || provider.npi.includes(search)
      const matchesStatus = statusFilter === "all" || provider.status === statusFilter
      const matchesSpecialty = specialtyFilter === "all" || provider.specialty === specialtyFilter
      return matchesSearch && matchesStatus && matchesSpecialty
    })
  }, [search, statusFilter, specialtyFilter])

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "approved":
        return <Badge className="bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-400">Approved</Badge>
      case "pending":
        return <Badge className="bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-400">Pending</Badge>
      case "changes-required":
        return (
          <Badge className="bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-400">Changes Required</Badge>
        )
      case "rejected":
        return <Badge className="bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-400">Rejected</Badge>
      default:
        return <Badge>Unknown</Badge>
    }
  }

  const handleSelectAll = () => {
    if (selectedProviders.length === filteredProviders.length) {
      setSelectedProviders([])
    } else {
      setSelectedProviders(filteredProviders.map((p) => p.id))
    }
  }

  const handleSelectProvider = (id: string) => {
    setSelectedProviders((prev) => (prev.includes(id) ? prev.filter((p) => p !== id) : [...prev, id]))
  }

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-foreground">Provider Management</h1>
          <p className="mt-2 text-muted-foreground">Manage and validate healthcare providers in your network</p>
        </div>
        <Button className="gap-2">
          <Plus className="h-4 w-4" />
          Add Provider
        </Button>
      </div>

      {/* Stats */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Total Providers</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{mockProviders.length}</div>
            <p className="text-xs text-muted-foreground mt-1">+5 this month</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Approved</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-green-600">
              {mockProviders.filter((p) => p.status === "approved").length}
            </div>
            <p className="text-xs text-muted-foreground mt-1">
              {Math.round((mockProviders.filter((p) => p.status === "approved").length / mockProviders.length) * 100)}%
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Pending Review</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-600">
              {mockProviders.filter((p) => p.status === "pending").length}
            </div>
            <p className="text-xs text-muted-foreground mt-1">Awaiting validation</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">Issues</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-red-600">
              {mockProviders.filter((p) => p.status === "rejected" || p.status === "changes-required").length}
            </div>
            <p className="text-xs text-muted-foreground mt-1">Need attention</p>
          </CardContent>
        </Card>
      </div>

      {/* Search and Filters */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base">Search & Filter</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col gap-3 md:flex-row md:items-end md:gap-4">
            <div className="flex-1">
              <label className="text-sm font-medium text-foreground mb-2 block">Search</label>
              <div className="relative">
                <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  placeholder="Search by name or NPI..."
                  className="pl-10"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>
            </div>
            <div className="min-w-40">
              <label className="text-sm font-medium text-foreground mb-2 block">Status</label>
              <Select value={statusFilter} onValueChange={setStatusFilter}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Statuses</SelectItem>
                  <SelectItem value="approved">Approved</SelectItem>
                  <SelectItem value="pending">Pending</SelectItem>
                  <SelectItem value="changes-required">Changes Required</SelectItem>
                  <SelectItem value="rejected">Rejected</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="min-w-40">
              <label className="text-sm font-medium text-foreground mb-2 block">Specialty</label>
              <Select value={specialtyFilter} onValueChange={setSpecialtyFilter}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Specialties</SelectItem>
                  {specialties.map((specialty) => (
                    <SelectItem key={specialty} value={specialty}>
                      {specialty}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Providers Table */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Providers</CardTitle>
              <CardDescription>
                Showing {filteredProviders.length} of {mockProviders.length} providers
              </CardDescription>
            </div>
            {selectedProviders.length > 0 && (
              <div className="flex gap-2">
                <Button variant="outline" size="sm" className="gap-2 bg-transparent">
                  <Download className="h-4 w-4" />
                  Export ({selectedProviders.length})
                </Button>
              </div>
            )}
          </div>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="w-12">
                    <Checkbox
                      checked={selectedProviders.length === filteredProviders.length && filteredProviders.length > 0}
                      onCheckedChange={handleSelectAll}
                    />
                  </TableHead>
                  <TableHead>Provider Name</TableHead>
                  <TableHead>NPI</TableHead>
                  <TableHead>Specialty</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead className="text-right">Compliance</TableHead>
                  <TableHead>Last Validation</TableHead>
                  <TableHead className="w-16">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredProviders.length > 0 ? (
                  filteredProviders.map((provider) => (
                    <TableRow key={provider.id} className="hover:bg-accent/5">
                      <TableCell>
                        <Checkbox
                          checked={selectedProviders.includes(provider.id)}
                          onCheckedChange={() => handleSelectProvider(provider.id)}
                        />
                      </TableCell>
                      <TableCell className="font-medium">{provider.name}</TableCell>
                      <TableCell className="font-mono text-sm">{provider.npi}</TableCell>
                      <TableCell>{provider.specialty}</TableCell>
                      <TableCell>{getStatusBadge(provider.status)}</TableCell>
                      <TableCell className="text-right">
                        <div className="flex items-center justify-end gap-2">
                          <div className="w-12 bg-muted rounded h-2">
                            <div
                              className={`h-full rounded ${
                                provider.compliance >= 95
                                  ? "bg-green-500"
                                  : provider.compliance >= 80
                                    ? "bg-amber-500"
                                    : "bg-red-500"
                              }`}
                              style={{ width: `${provider.compliance}%` }}
                            />
                          </div>
                          <span className="text-sm font-medium">{provider.compliance}%</span>
                        </div>
                      </TableCell>
                      <TableCell className="text-sm text-muted-foreground">{provider.lastValidation}</TableCell>
                      <TableCell>
                        <Button variant="ghost" size="sm">
                          View
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))
                ) : (
                  <TableRow>
                    <TableCell colSpan={8} className="text-center py-8 text-muted-foreground">
                      No providers found matching your filters
                    </TableCell>
                  </TableRow>
                )}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
