import { useState } from 'react'
import AppointmentBoardScreen from './screens/AppointmentBoardScreen.jsx'
import AppointmentFormScreen from './screens/AppointmentFormScreen.jsx'
import ReportsScreen from './screens/ReportsScreen.jsx'

// Componente principal: dibuja el menú de arriba y la pantalla elegida.
function App() {
  // Qué pantalla se ve: 'board' (tablero de citas), 'form' (formulario) o 'reports' (reportes)
  const [screen, setScreen] = useState('board')
  // Número de la cita que se está editando. null = cita nueva.
  const [editingId, setEditingId] = useState(null)

  // Abre el formulario. Si id es null, es para crear una cita nueva.
  const openForm = (id) => {
    setEditingId(id)
    setScreen('form')
  }

  return (
    <>
      <header className="app-header">
        <span className="logo">🐾 VetCare</span>
        <nav>
          <button className={screen === 'reports' ? 'tab' : 'tab active'} onClick={() => setScreen('board')}>
            Citas
          </button>
          <button className={screen === 'reports' ? 'tab active' : 'tab'} onClick={() => setScreen('reports')}>
            Reportes
          </button>
        </nav>
      </header>

      {screen === 'board' && <AppointmentBoardScreen onOpenForm={openForm} />}
      {screen === 'form' && <AppointmentFormScreen appointmentId={editingId} onClose={() => setScreen('board')} />}
      {screen === 'reports' && <ReportsScreen />}
    </>
  )
}

export default App
