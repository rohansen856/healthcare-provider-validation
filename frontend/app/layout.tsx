"use client"

import type React from "react"
import type { Metadata } from "next"
import { Geist, Geist_Mono } from "next/font/google"
import { Analytics } from "@vercel/analytics/next"
import { SidebarProvider } from "@/components/ui/sidebar"
import { AppSidebar } from "@/components/app-sidebar"
import { AppHeader } from "@/components/app-header"
import { usePathname } from "next/navigation"
import "./globals.css"

const _geist = Geist({ subsets: ["latin"] })
const _geistMono = Geist_Mono({ subsets: ["latin"] })

// export const metadata: Metadata = {
//   title: "Healthcare Provider Validation Dashboard",
//   description: "Enterprise provider data validation and compliance management",
//   generator: "v0.app",
//   icons: {
//     icon: [
//       {
//         url: "/icon-light-32x32.png",
//         media: "(prefers-color-scheme: light)",
//       },
//       {
//         url: "/icon-dark-32x32.png",
//         media: "(prefers-color-scheme: dark)",
//       },
//       {
//         url: "/icon.svg",
//         type: "image/svg+xml",
//       },
//     ],
//     apple: "/apple-icon.png",
//   },
// }

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode
}>) {
    const pathname = usePathname()
  
    // Page titles mapping
    const pageTitles: Record<string, string> = {
      "/dashboard": "Dashboard",
      "/providers": "Provider Management",
      "/workflows": "Validation Workflows",
      "/analytics": "Quality Analytics",
      "/reports": "Compliance Reports",
      "/settings": "Settings",
    }
  
  const title = pageTitles[pathname] || "Dashboard"

  return (
    <html lang="en">
      <body className={`font-sans antialiased`}>
        <SidebarProvider>
          <AppSidebar />
          <div className="flex w-full flex-col">
            <AppHeader title={title} />
            <main className="flex-1 overflow-auto bg-background">{children}</main>
          </div>
        </SidebarProvider>
        <Analytics />
      </body>
    </html>
  )
}
