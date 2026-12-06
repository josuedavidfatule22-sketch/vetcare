import { useState, useEffect } from 'react'
import { createAppointment, getAppointment, getPets, getVeterinarians, updateAppointment } from '../api/vetcareApi.js'

// Formulario para crear una cita nueva o editar una que ya existe.
// appointmentId = null → cita nueva. onClose() vuelve al tablero.
function AppointmentFormScreen({ appointmentId, onClose }) {
  const isEditing = appointmentId !== null

  // Listas para elegir
  const [pets, setPets] = useState([])
  const [veterinarians, setVeterinarians] = useState([])

  // Un estado por cada campo del formulario
  const [petId, setPetId] = useState('')
  const [veterinarianId, setVeterinarianId] = useState('')
  const [date, setDate] = useState('')
  const [time, setTime] = useState('')
  const [reason, setReason] = useState('')
  const [notes, setNotes] = useState('')

  const [errors, setErrors] = useState({}) // errores de cada campo, ej.: { petId: 'Falta elegir la mascota' }
  const [loading, setLoading] = useState(false) // true mientras se guarda
  const [serverError, setServerError] = useState('') // mensaje si el backend dice que no

  // Trae las mascotas y los veterinarios. Si se está editando, también los datos de la cita.
  const loadData = async () => {
    try {
      setPets(await getPets())
      setVeterinarians(await getVeterinarians())

      if (isEditing) {
        const appointment = await getAppointment(appointmentId)
        setPetId(appointment.pet_id)
        setVeterinarianId(appointment.veterinarian_id)
        setDate(appointment.scheduled_at.slice(0, 10)) // "2026-12-18"
        setTime(appointment.scheduled_at.slice(11, 16)) // "11:00"
        setReason(appointment.reason)
        setNotes(appointment.notes || '') // si no tiene notas, queda vacío
      }
    } catch (error) {
      setServerError(error.message)
    }
  }

  // Se ejecuta una sola vez, al abrir el formulario
  useEffect(() => {
    loadData()
  }, [])

  // Botón Guardar
  const handleSubmit = async (e) => {
    e.preventDefault() // evita que el navegador recargue la página
    setServerError('')

    // 1. Revisar que no falte nada
    let newErrors = {}

    if (petId === '') {
      newErrors.petId = 'Falta elegir la mascota'
    }
    if (veterinarianId === '') {
      newErrors.veterinarianId = 'Falta elegir el veterinario'
    }
    if (date === '') {
      newErrors.date = 'Falta la fecha'
    }
    if (time === '') {
      newErrors.time = 'Falta la hora'
    }
    if (reason.trim() === '') {
      newErrors.reason = 'El motivo es obligatorio'
    } else if (reason.trim().length < 3) {
      newErrors.reason = 'Mínimo 3 caracteres'
    }

    setErrors(newErrors)

    // 2. Si no hay errores, se envía al backend
    if (Object.keys(newErrors).length === 0) {
      setLoading(true)

      // Los datos con los nombres que espera el backend
      const requestData = {
        pet_id: Number(petId),
        veterinarian_id: Number(veterinarianId),
        scheduled_at: date + 'T' + time + ':00', // "2026-12-18T11:00:00"
        reason: reason.trim(),
        notes: notes.trim() || null // si está vacío se manda null (sin notas)
      }

      try {
        if (isEditing) {
          await updateAppointment(appointmentId, requestData)
        } else {
          await createAppointment(requestData)
        }
        onClose() // guardó bien: vuelve al tablero
      } catch (error) {
        setServerError(error.message)
      } finally {
        setLoading(false)
      }
    }
  }

  return (
    <main className="form-page">
      <form className="paper-card" onSubmit={handleSubmit}>
        <h2>{isEditing ? 'Editar cita #' + appointmentId : 'Nueva cita'}</h2>

        {serverError && (
          <p className="error-message">{serverError}</p>
        )}

        <div className="field">
          <label>Mascota</label>
          <select className="input" value={petId} onChange={(e) => setPetId(e.target.value)}>
            <option value="">Elige la mascota…</option>
            {pets.map((pet) => (
              <option key={pet.id} value={pet.id}>{pet.label}</option>
            ))}
          </select>
          <p className="error">{errors.petId || ''}</p>
        </div>

        <div className="field">
          <label>Veterinario</label>
          <select className="input" value={veterinarianId} onChange={(e) => setVeterinarianId(e.target.value)}>
            <option value="">Elige el veterinario…</option>
            {veterinarians.map((vet) => (
              <option key={vet.id} value={vet.id}>{vet.label}</option>
            ))}
          </select>
          <p className="error">{errors.veterinarianId || ''}</p>
        </div>

        <div className="two-columns">
          <div className="field">
            <label>Fecha</label>
            <input className="input" type="date" value={date} onChange={(e) => setDate(e.target.value)} />
            <p className="error">{errors.date || ''}</p>
          </div>

          <div className="field">
            <label>Hora</label>
            <input className="input" type="time" value={time} onChange={(e) => setTime(e.target.value)} />
            <p className="error">{errors.time || ''}</p>
          </div>
        </div>

        <div className="field">
          <label>Motivo</label>
          <input
            className="input"
            type="text"
            maxLength={200}
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            placeholder="Ej.: Vacunación anual"
          />
          <p className="error">{errors.reason || ''}</p>
        </div>

        <div className="field">
          <label>Notas (opcional)</label>
          <textarea className="input" maxLength={1000} value={notes} onChange={(e) => setNotes(e.target.value)} />
        </div>

        <div className="button-row">
          <button type="submit" className="tape tape-green big" disabled={loading}>
            {loading ? 'Guardando...' : 'Guardar'}
          </button>
          <button type="button" className="tape tape-white big" onClick={onClose}>
            Volver
          </button>
        </div>
      </form>
    </main>
  )
}

export default AppointmentFormScreen
