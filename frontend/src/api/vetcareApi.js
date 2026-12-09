// Este archivo habla con el backend. Las pantallas nunca usan fetch directo, usan estas funciones.

// Hace un pedido al backend y devuelve lo que responde.
// Si el backend responde con error, lanza el mensaje que mandó.
const requestApi = async (path, method = 'GET', data = null) => {
  const response = await fetch('/api' + path, {
    method: method,
    headers: {
      'Content-Type': 'application/json'
    },
    body: data ? JSON.stringify(data) : null
  })

  // 204 = se borró y no hay nada que devolver
  if (response.status === 204) {
    return null
  }

  const result = await response.json()

  // El backend manda los errores así: { "detail": "mensaje" }
  if (!response.ok) {
    throw new Error(result.detail)
  }

  return result
}

// Una función por cada ruta del backend
// encodeURIComponent convierte & # ? y espacios en texto seguro para la URL
export const getAppointments = (search, status) => requestApi('/appointments?q=' + encodeURIComponent(search) + '&status=' + encodeURIComponent(status))
export const getAppointment = (id) => requestApi('/appointments/' + id)
export const createAppointment = (data) => requestApi('/appointments', 'POST', data)
export const updateAppointment = (id, data) => requestApi('/appointments/' + id, 'PUT', data)
export const changeStatus = (id, status) => requestApi('/appointments/' + id + '/status', 'PATCH', { status: status })
export const deleteAppointment = (id) => requestApi('/appointments/' + id, 'DELETE')
export const getPets = () => requestApi('/catalogs/pets')
export const getVeterinarians = () => requestApi('/catalogs/veterinarians')
export const getReport = (name) => requestApi('/reports/' + name)
