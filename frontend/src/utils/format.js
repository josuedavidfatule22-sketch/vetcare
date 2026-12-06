const MONTHS = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']

// Convierte "2026-12-18T11:00:00" en "18 dic 2026 · 11:00"
export const formatDate = (date) => {
  const year = date.slice(0, 4) // "2026"
  const month = MONTHS[Number(date.slice(5, 7)) - 1] // "12" → "dic"
  const day = Number(date.slice(8, 10)) // "18"
  const time = date.slice(11, 16) // "11:00"
  return day + ' ' + month + ' ' + year + ' · ' + time
}

// Convierte 4095000 en "$ 4.095.000"
export const formatMoney = (amount) => {
  return '$ ' + Number(amount).toLocaleString('es-CO')
}
