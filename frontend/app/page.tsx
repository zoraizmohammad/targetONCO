'use client'

import { motion } from 'framer-motion'
import { Sidebar } from '@/components/layout/Sidebar'
import { CaseHeader } from '@/components/layout/CaseHeader'
import { MainWorkspace } from '@/components/layout/MainWorkspace'

export default function Home() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.3 }}
      className="flex h-screen overflow-hidden bg-slate-900"
    >
      <Sidebar />
      <div className="flex flex-1 flex-col overflow-hidden">
        <CaseHeader />
        <MainWorkspace />
      </div>
    </motion.div>
  )
}

