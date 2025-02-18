"use client"

import { useState } from "react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog"
import { Bell, Lock, Users, LogOut, Trash2, Plus, Shield, Eye, EyeOff } from "lucide-react"

interface TeamMember {
  id: string
  name: string
  email: string
  role: "admin" | "manager" | "analyst" | "viewer"
  joinDate: string
  lastActive: string
  status: "active" | "inactive"
}

const teamMembers: TeamMember[] = [
  {
    id: "1",
    name: "You",
    email: "you@hospital.com",
    role: "admin",
    joinDate: "2023-01-15",
    lastActive: "Now",
    status: "active",
  },
  {
    id: "2",
    name: "Dr. Robert Taylor",
    email: "robert.taylor@hospital.com",
    role: "manager",
    joinDate: "2023-03-20",
    lastActive: "2 hours ago",
    status: "active",
  },
  {
    id: "3",
    name: "Sarah Wilson",
    email: "sarah.wilson@hospital.com",
    role: "analyst",
    joinDate: "2023-06-10",
    lastActive: "1 day ago",
    status: "active",
  },
  {
    id: "4",
    name: "James Anderson",
    email: "james.anderson@hospital.com",
    role: "viewer",
    joinDate: "2024-02-01",
    lastActive: "1 week ago",
    status: "inactive",
  },
]

export default function SettingsPage() {
  const [showDeleteDialog, setShowDeleteDialog] = useState(false)
  const [selectedMember, setSelectedMember] = useState<string | null>(null)
  const [showPassword, setShowPassword] = useState(false)

  const getRoleBadge = (role: string) => {
    const colors: Record<string, string> = {
      admin: "bg-purple-100 text-purple-800 dark:bg-purple-950 dark:text-purple-400",
      manager: "bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-400",
      analyst: "bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-400",
      viewer: "bg-gray-100 text-gray-800 dark:bg-gray-950 dark:text-gray-400",
    }
    return <Badge className={colors[role] || colors.viewer}>{role}</Badge>
  }

  return (
    <div className="space-y-6 p-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-foreground">Settings</h1>
        <p className="mt-2 text-muted-foreground">Manage your account, team, and system preferences</p>
      </div>

      {/* Tabs */}
      <Tabs defaultValue="profile" className="w-full">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="profile">Profile</TabsTrigger>
          <TabsTrigger value="notifications">Notifications</TabsTrigger>
          <TabsTrigger value="team">Team</TabsTrigger>
          <TabsTrigger value="security">Security</TabsTrigger>
        </TabsList>

        {/* Profile Tab */}
        <TabsContent value="profile" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Personal Information</CardTitle>
              <CardDescription>Update your profile details and preferences</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Profile Picture */}
              <div>
                <label className="text-sm font-medium text-foreground mb-4 block">Profile Picture</label>
                <div className="flex items-center gap-4">
                  <div className="h-16 w-16 rounded-lg bg-primary/10 flex items-center justify-center">
                    <span className="text-lg font-semibold text-primary">YT</span>
                  </div>
                  <Button variant="outline" size="sm">
                    Change Picture
                  </Button>
                </div>
              </div>

              {/* Basic Information */}
              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label className="text-sm font-medium text-foreground mb-2 block">First Name</label>
                  <Input defaultValue="Your" />
                </div>
                <div>
                  <label className="text-sm font-medium text-foreground mb-2 block">Last Name</label>
                  <Input defaultValue="Team" />
                </div>
              </div>

              {/* Email and Role */}
              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label className="text-sm font-medium text-foreground mb-2 block">Email</label>
                  <Input type="email" defaultValue="you@hospital.com" />
                </div>
                <div>
                  <label className="text-sm font-medium text-foreground mb-2 block">Role</label>
                  <div className="px-3 py-2 border border-border rounded-md bg-muted text-sm text-foreground">
                    Administrator
                  </div>
                </div>
              </div>

              {/* Organization */}
              <div>
                <label className="text-sm font-medium text-foreground mb-2 block">Organization</label>
                <Input defaultValue="City Medical Center" />
              </div>

              {/* Preferences */}
              <div>
                <label className="text-sm font-medium text-foreground mb-3 block">Preferences</label>
                <div className="space-y-2">
                  <label className="flex items-center gap-3">
                    <input type="checkbox" defaultChecked className="rounded" />
                    <span className="text-sm text-foreground">Receive system notifications</span>
                  </label>
                  <label className="flex items-center gap-3">
                    <input type="checkbox" defaultChecked className="rounded" />
                    <span className="text-sm text-foreground">Receive weekly summary reports</span>
                  </label>
                  <label className="flex items-center gap-3">
                    <input type="checkbox" className="rounded" />
                    <span className="text-sm text-foreground">Allow analytics tracking</span>
                  </label>
                </div>
              </div>

              {/* Save Button */}
              <div className="flex gap-2 pt-4">
                <Button>Save Changes</Button>
                <Button variant="outline">Cancel</Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Notifications Tab */}
        <TabsContent value="notifications" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Bell className="h-5 w-5" />
                Notification Preferences
              </CardTitle>
              <CardDescription>Control how you receive alerts and updates</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Email Notifications */}
              <div>
                <h3 className="font-semibold text-foreground mb-3">Email Notifications</h3>
                <div className="space-y-3">
                  {[
                    { label: "Validation Completed", description: "Get notified when provider validations complete" },
                    { label: "Issues Found", description: "Alert when validation issues are detected" },
                    { label: "Monthly Reports", description: "Receive monthly compliance reports" },
                    { label: "Team Updates", description: "Notifications about team member activities" },
                    { label: "System Alerts", description: "Important system maintenance and updates" },
                  ].map((notif, idx) => (
                    <label
                      key={idx}
                      className="flex items-center justify-between p-3 border border-border rounded-lg cursor-pointer hover:bg-muted/50 transition-colors"
                    >
                      <div>
                        <p className="font-medium text-foreground text-sm">{notif.label}</p>
                        <p className="text-xs text-muted-foreground">{notif.description}</p>
                      </div>
                      <input type="checkbox" defaultChecked className="rounded" />
                    </label>
                  ))}
                </div>
              </div>

              {/* In-App Notifications */}
              <div className="pt-4 border-t border-border">
                <h3 className="font-semibold text-foreground mb-3">In-App Notifications</h3>
                <div className="space-y-3">
                  {[
                    { label: "Important Updates", description: "Show important system updates in app" },
                    { label: "Task Reminders", description: "Remind you of pending validation tasks" },
                  ].map((notif, idx) => (
                    <label
                      key={idx}
                      className="flex items-center justify-between p-3 border border-border rounded-lg cursor-pointer hover:bg-muted/50 transition-colors"
                    >
                      <div>
                        <p className="font-medium text-foreground text-sm">{notif.label}</p>
                        <p className="text-xs text-muted-foreground">{notif.description}</p>
                      </div>
                      <input type="checkbox" defaultChecked className="rounded" />
                    </label>
                  ))}
                </div>
              </div>

              {/* Save Button */}
              <div className="flex gap-2 pt-4">
                <Button>Save Preferences</Button>
                <Button variant="outline">Reset to Default</Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Team Tab */}
        <TabsContent value="team" className="space-y-4">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-3">
              <div>
                <CardTitle className="flex items-center gap-2">
                  <Users className="h-5 w-5" />
                  Team Members
                </CardTitle>
                <CardDescription>Manage team access and permissions</CardDescription>
              </div>
              <Button className="gap-2">
                <Plus className="h-4 w-4" />
                Invite Member
              </Button>
            </CardHeader>
            <CardContent>
              <div className="overflow-x-auto">
                <div className="space-y-2 min-w-full">
                  {teamMembers.map((member) => (
                    <div
                      key={member.id}
                      className="flex items-center justify-between p-3 border border-border rounded-lg hover:bg-muted/50 transition-colors"
                    >
                      <div className="flex-1">
                        <p className="font-medium text-foreground">{member.name}</p>
                        <p className="text-xs text-muted-foreground">{member.email}</p>
                      </div>
                      <div className="flex items-center gap-3">
                        <div className="text-right mr-2">
                          <p className="text-xs text-muted-foreground">Last active</p>
                          <p className="text-sm font-medium text-foreground">{member.lastActive}</p>
                        </div>
                        {getRoleBadge(member.role)}
                        {member.id !== "1" && (
                          <Button
                            variant="ghost"
                            size="sm"
                            onClick={() => {
                              setSelectedMember(member.id)
                              setShowDeleteDialog(true)
                            }}
                          >
                            <Trash2 className="h-4 w-4" />
                          </Button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Role Information */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Role Permissions</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3 text-sm">
                {[
                  { role: "Admin", perms: "Full system access, manage team, configure settings" },
                  { role: "Manager", perms: "Manage workflows, view all reports, manage team" },
                  { role: "Analyst", perms: "Execute validations, view reports, manage providers" },
                  { role: "Viewer", perms: "View-only access to dashboards and reports" },
                ].map((item, idx) => (
                  <div key={idx} className="flex gap-3">
                    <div className="font-medium text-foreground min-w-20">{item.role}:</div>
                    <p className="text-muted-foreground">{item.perms}</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Security Tab */}
        <TabsContent value="security" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Lock className="h-5 w-5" />
                Password & Security
              </CardTitle>
              <CardDescription>Manage your account security settings</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Change Password */}
              <div>
                <h3 className="font-semibold text-foreground mb-3">Change Password</h3>
                <div className="space-y-3">
                  <div>
                    <label className="text-sm font-medium text-foreground mb-2 block">Current Password</label>
                    <div className="relative">
                      <Input type={showPassword ? "text" : "password"} placeholder="Enter current password" />
                      <button
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                        onClick={() => setShowPassword(!showPassword)}
                      >
                        {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </button>
                    </div>
                  </div>
                  <div>
                    <label className="text-sm font-medium text-foreground mb-2 block">New Password</label>
                    <Input type="password" placeholder="Enter new password" />
                  </div>
                  <div>
                    <label className="text-sm font-medium text-foreground mb-2 block">Confirm Password</label>
                    <Input type="password" placeholder="Confirm new password" />
                  </div>
                </div>
              </div>

              {/* Two-Factor Authentication */}
              <div className="pt-4 border-t border-border">
                <h3 className="font-semibold text-foreground mb-3 flex items-center gap-2">
                  <Shield className="h-4 w-4" />
                  Two-Factor Authentication
                </h3>
                <p className="text-sm text-muted-foreground mb-4">
                  Add an extra layer of security to your account with two-factor authentication.
                </p>
                <Button variant="outline" className="gap-2 bg-transparent">
                  <Shield className="h-4 w-4" />
                  Enable 2FA
                </Button>
              </div>

              {/* Active Sessions */}
              <div className="pt-4 border-t border-border">
                <h3 className="font-semibold text-foreground mb-3">Active Sessions</h3>
                <div className="space-y-2">
                  {[
                    { device: "Chrome on MacOS", location: "San Francisco, CA", time: "Current session" },
                    { device: "Safari on iPhone", location: "San Francisco, CA", time: "2 hours ago" },
                  ].map((session, idx) => (
                    <div key={idx} className="flex items-center justify-between p-3 border border-border rounded-lg">
                      <div>
                        <p className="font-medium text-foreground text-sm">{session.device}</p>
                        <p className="text-xs text-muted-foreground">
                          {session.location} • {session.time}
                        </p>
                      </div>
                      <Button variant="outline" size="sm">
                        Sign Out
                      </Button>
                    </div>
                  ))}
                </div>
              </div>

              {/* Save Button */}
              <div className="flex gap-2 pt-4">
                <Button>Update Security</Button>
                <Button variant="outline">Cancel</Button>
              </div>
            </CardContent>
          </Card>

          {/* Danger Zone */}
          <Card className="border-destructive/20">
            <CardHeader>
              <CardTitle className="text-destructive">Danger Zone</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <p className="text-sm text-muted-foreground">
                  Be careful with these actions. They cannot be easily undone.
                </p>
                <Button variant="outline" className="gap-2 text-destructive hover:text-destructive bg-transparent">
                  <LogOut className="h-4 w-4" />
                  Sign Out of All Devices
                </Button>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>

      {/* Delete Member Dialog */}
      <AlertDialog open={showDeleteDialog} onOpenChange={setShowDeleteDialog}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Remove Team Member?</AlertDialogTitle>
            <AlertDialogDescription>
              This action will remove the team member from your organization. They will no longer have access to the
              system.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <div className="flex gap-3">
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction className="bg-destructive hover:bg-destructive/90">Remove Member</AlertDialogAction>
          </div>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  )
}
