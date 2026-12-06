import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import './index.css'

// Dibuja la app dentro del <div id="root"> de index.html
createRoot(document.getElementById('root')).render(<App />)
