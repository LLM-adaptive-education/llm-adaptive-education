import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import '@fontsource-variable/atkinson-hyperlegible-next'
import './index.css'
import App from './App.tsx'

// Kayıtlı tema ilk boyamadan önce uygulanır; aksi halde koyu tema seçen kişi bir an açık tema görür.
try {
  if (localStorage.getItem('proje_a.theme') === 'dark') document.documentElement.dataset.theme = 'dark'
} catch {
  /* gizli pencere vb. */
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
