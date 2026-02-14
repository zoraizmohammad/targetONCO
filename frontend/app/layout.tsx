import type { Metadata } from 'next'
import { Inter, JetBrains_Mono } from 'next/font/google'
import React from 'react'
import './globals.css'
import { AgentProvider } from '@/contexts/AgentContext'
import { ReportProvider } from '@/contexts/ReportContext'

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
})

const jetbrainsMono = JetBrains_Mono({
  subsets: ['latin'],
  variable: '--font-mono',
  display: 'swap',
})

export const metadata: Metadata = {
  title: 'MedAgent Command Center',
  description: 'Multi-agent medical AI dashboard for clinical analysis',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.variable} ${jetbrainsMono.variable} font-sans antialiased`}>
        <AgentProvider>
          <ReportProvider>
            {children}
          </ReportProvider>
        </AgentProvider>
      </body>
    </html>
  )
}

