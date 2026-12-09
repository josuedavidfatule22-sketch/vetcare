import { useState, useEffect } from 'react'
import { changeStatus, deleteAppointment, getAppointments } from '../api/vetcareApi.js'
import { formatDate } from '../utils/format.js'

const NOTES_PER_PAGE = 12 // cuántas notas se ven por página

// Color de la nota según el estado de la cita
const NOTE_COLORS = { Programada: 'note-yellow', Completada: 'note-lilac', Cancelada: 'note-pink' }

// Pantalla principal: muestra las citas como notas adhesivas.
// onOpenForm(id) abre el formulario (id = null para una cita nueva).
function AppointmentBoardScreen({ onOpenForm }) {
  const [appointments, setAppointments] = useState([]) // las citas que manda el backend
  const [serverError, setServerError] = useState('') // mensaje si algo falla
  const [search, setSearch] = useState('') // lo que se escribe en el buscador
  const [status, setStatus] = useState('') // filtro: '' (todas), 'Programada', 'Completada' o 'Cancelada'
  const [page, setPage] = useState(1) // página que se está viendo
  const [openMenu, setOpenMenu] = useState(null) // id de la cita con el menú ⋮ abierto (null = ninguno)

  // Pide las citas al backend y las guarda
  const loadAppointments = async () => {
    try {
      const data = await getAppointments(search, status)
      setAppointments(data)
      setServerError('')
    } catch (error) {
      setServerError(error.message)
    }
  }

  // Se ejecuta al abrir la pantalla y cada vez que cambia el buscador o el filtro
  useEffect(() => {
    loadAppointments()
    setPage(1)
  }, [search, status])

  // Botones Completar y Cancelar: preguntan y cambian el estado de la cita
  const handleChangeStatus = async (appointment, newStatus) => {
    setOpenMenu(null)
    const accepted = window.confirm('¿Marcar la cita de ' + appointment.pet_name + ' como ' + newStatus + '?')
    if (!accepted) {
      return
    }

    try {
      await changeStatus(appointment.id, newStatus)
      loadAppointments()
    } catch (error) {
      alert(error.message)
    }
  }

  // Opción Eliminar: pregunta y borra la cita
  const handleDelete = async (appointment) => {
    setOpenMenu(null)
    const accepted = window.confirm('¿Eliminar la cita de ' + appointment.pet_name + '? No se puede deshacer.')
    if (!accepted) {
      return
    }

    try {
      await deleteAppointment(appointment.id)
      loadAppointments()
    } catch (error) {
      alert(error.message)
    }
  }

  // Botón ⋮: abre el menú de esa cita, o lo cierra si ya estaba abierto
  const toggleMenu = (id) => {
    setOpenMenu(openMenu === id ? null : id)
  }

  // Cambia de página y sube al inicio de la lista
  const goToPage = (newPage) => {
    setPage(newPage)
    window.scrollTo(0, 0)
  }

  // Páginas: de todas las citas, solo se muestran las de la página actual
  const totalPages = Math.max(1, Math.ceil(appointments.length / NOTES_PER_PAGE))
  const notesOnPage = appointments.slice((page - 1) * NOTES_PER_PAGE, page * NOTES_PER_PAGE)

  return (
    <main>
      <div className="page-header">
        <h1>Tablero de citas</h1>
        <button className="main-button" onClick={() => onOpenForm(null)}>
          + Nueva cita
        </button>
        <input
          className="search-box"
          type="search"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Buscar mascota, dueño, vet o motivo…"
        />
      </div>

      {/* Filtros por estado */}
      <div className="filters">
        Estado:
        <button className={status === '' ? 'filter active' : 'filter'} onClick={() => setStatus('')}>
          Todas
        </button>
        <button className={status === 'Programada' ? 'filter active' : 'filter'} onClick={() => setStatus('Programada')}>
          Programadas
        </button>
        <button className={status === 'Completada' ? 'filter active' : 'filter'} onClick={() => setStatus('Completada')}>
          Completadas
        </button>
        <button className={status === 'Cancelada' ? 'filter active' : 'filter'} onClick={() => setStatus('Cancelada')}>
          Canceladas
        </button>
        <span className="total">{appointments.length} citas</span>
      </div>

      {serverError && (
        <p className="error-message">
          {serverError}
          <button className="tape tape-white" onClick={loadAppointments}>Reintentar</button>
        </p>
      )}

      <div className="notes-grid">
        {/* Una nota por cada cita de esta página */}
        {notesOnPage.map((appointment) => (
          <article key={appointment.id} className={'sticky-note ' + NOTE_COLORS[appointment.status]}>
            <span className="note-id">#{appointment.id}</span>
            <h3>{appointment.pet_name}</h3>
            <span className="note-date">{formatDate(appointment.scheduled_at)}</span>
            <p className="note-reason">{appointment.reason}</p>
            <p className="note-details">
              Dueño: {appointment.owner_name}
              <br />
              Vet: {appointment.veterinarian_name}
            </p>

            {/* Si la cita ya no está programada, se ve su estado en un círculo */}
            {appointment.status !== 'Programada' && (
              <span className="status-stamp">{appointment.status}</span>
            )}

            <div className="note-buttons">
              {/* Completar solo sale si la cita está programada */}
              {appointment.status === 'Programada' && (
                <button className="tape tape-green" onClick={() => handleChangeStatus(appointment, 'Completada')}>
                  Completar
                </button>
              )}
              <button className="tape tape-white" onClick={() => onOpenForm(appointment.id)}>
                Editar
              </button>
              <button className="menu-button" onClick={() => toggleMenu(appointment.id)} title="Más opciones">
                ⋮
              </button>

              {/* Menú ⋮ con Cancelar (solo si está programada) y Eliminar */}
              {openMenu === appointment.id && (
                <div className="note-menu">
                  {appointment.status === 'Programada' && (
                    <button onClick={() => handleChangeStatus(appointment, 'Cancelada')}>Cancelar cita</button>
                  )}
                  <button className="danger" onClick={() => handleDelete(appointment)}>Eliminar</button>
                </div>
              )}
            </div>
          </article>
        ))}
      </div>

      {/* Cambio de página al final de la lista */}
      <div className="pagination">
        <button className="tape tape-white" disabled={page === 1} onClick={() => goToPage(page - 1)}>
          Anterior
        </button>
        Página {page} de {totalPages}
        <button className="tape tape-white" disabled={page === totalPages} onClick={() => goToPage(page + 1)}>
          Siguiente
        </button>
      </div>
    </main>
  )
}

export default AppointmentBoardScreen
