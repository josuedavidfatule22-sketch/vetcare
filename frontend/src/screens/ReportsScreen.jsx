import { useState, useEffect } from 'react'
import { getReport } from '../api/vetcareApi.js'
import { formatDate, formatMoney } from '../utils/format.js'

// Los 5 reportes.
// name = ruta en el backend. columns = { campo que manda el backend: 'Título de la columna' }
// wide = true → la nota ocupa todo el ancho (porque tiene muchas columnas)
const REPORTS = [
  {
    name: 'appointments-by-veterinarian',
    title: '3 · Citas por veterinario',
    color: 'note-yellow',
    wide: true,
    columns: {
      veterinarian_name: 'Veterinario',
      specialty_name: 'Especialidad',
      total_appointments: 'Total',
      completed_count: 'Completadas',
      scheduled_count: 'Programadas',
      cancelled_count: 'Canceladas',
      total_billed: 'Facturado'
    }
  },
  {
    name: 'frequent-clients',
    title: '4 · Clientes frecuentes',
    color: 'note-lilac',
    columns: {
      client_name: 'Cliente',
      phone: 'Teléfono',
      completed_appointments: 'Citas completadas'
    }
  },
  {
    name: 'pets-without-appointments',
    title: '2 · Mascotas sin citas',
    color: 'note-pink',
    columns: {
      pet_name: 'Mascota',
      species_name: 'Especie',
      owner_name: 'Dueño',
      owner_phone: 'Teléfono'
    }
  },
  {
    name: 'high-value-appointments',
    title: '5 · Citas de mayor valor',
    color: 'note-yellow',
    columns: {
      appointment_id: '#',
      scheduled_at: 'Fecha',
      pet_name: 'Mascota',
      veterinarian_name: 'Veterinario',
      total_billed: 'Total'
    }
  },
  {
    name: 'appointments-detail',
    title: '1 · Detalle de las últimas 30 citas',
    color: 'note-lilac',
    wide: true,
    columns: {
      appointment_id: '#',
      scheduled_at: 'Fecha',
      pet_name: 'Mascota',
      species_name: 'Especie',
      owner_name: 'Dueño',
      veterinarian_name: 'Veterinario',
      specialty_name: 'Especialidad',
      reason: 'Motivo',
      status: 'Estado'
    }
  }
]

// Muestra el dinero y las fechas bonitos; lo demás tal cual
const showValue = (field, value) => {
  if (field === 'total_billed') {
    return formatMoney(value)
  }
  if (field === 'scheduled_at') {
    return formatDate(value)
  }
  return value
}

// Un reporte: pide sus filas al backend y las muestra en una tabla
function ReportNote({ report }) {
  const [rows, setRows] = useState([]) // las filas del reporte
  const [serverError, setServerError] = useState('')
  const fields = Object.keys(report.columns) // los nombres de los campos, ej.: ['pet_name', 'owner_name']

  const loadReport = async () => {
    try {
      const data = await getReport(report.name)
      setRows(data)
    } catch (error) {
      setServerError(error.message)
    }
  }

  // Se ejecuta una sola vez, al abrir la pantalla
  useEffect(() => {
    loadReport()
  }, [])

  return (
    <article className={report.wide ? 'report-note wide ' + report.color : 'report-note ' + report.color}>
      <h2>{report.title}</h2>

      {serverError && (
        <p className="error-message">{serverError}</p>
      )}

      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              {fields.map((field) => (
                <th key={field}>{report.columns[field]}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row, index) => (
              <tr key={index}>
                {fields.map((field) => (
                  <td key={field}>{showValue(field, row[field])}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </article>
  )
}

// Pantalla de reportes: dibuja una nota por cada reporte
function ReportsScreen() {
  return (
    <main>
      <h1>Reportes</h1>
      <div className="reports-grid">
        {REPORTS.map((report) => (
          <ReportNote key={report.name} report={report} />
        ))}
      </div>
    </main>
  )
}

export default ReportsScreen
