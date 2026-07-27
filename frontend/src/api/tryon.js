export class TryOnError extends Error {}

export async function requestTryOn(personFile, clothFile) {
  const formData = new FormData()
  formData.append('person_image', personFile)
  formData.append('cloth_image', clothFile)

  const response = await fetch('/api/v1/tryon', {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    const body = await response.json().catch(() => null)
    throw new TryOnError(body?.detail || `Request failed with status ${response.status}`)
  }

  const blob = await response.blob()
  return URL.createObjectURL(blob)
}
