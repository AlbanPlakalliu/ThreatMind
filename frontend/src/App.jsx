import { useState } from 'react'
import Sidebar from './components/Sidebar'
import Chat from './pages/Chat'
import Upload from './pages/Upload'
import ThreatIntel from './pages/ThreatIntel'
import IncidentReport from './pages/IncidentReport'
import KnowledgeBase from './pages/KnowledgeBase'
import History from './pages/History'

export default function App() {
  const [activePage, setActivePage] = useState('chat')

  const renderPage = () => {
    switch (activePage) {
      case 'chat':      return <Chat />
      case 'upload':    return <Upload />
      case 'threat':    return <ThreatIntel />
      case 'report':    return <IncidentReport />
      case 'knowledge': return <KnowledgeBase />
      case 'history':   return <History />
      default:          return <Chat />
    }
  }

  return (
    <div className="flex min-h-screen bg-[#0d1117]">
      <Sidebar activePage={activePage} setActivePage={setActivePage} />
      <main className="ml-64 flex-1 p-8">
        {renderPage()}
      </main>
    </div>
  )
}