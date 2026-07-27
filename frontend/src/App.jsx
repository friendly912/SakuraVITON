import { useEffect, useState } from 'react'
import ImageUploader from './components/ImageUploader'
import { requestTryOn, TryOnError } from './api/tryon'

function useObjectUrl(file) {
  const [url, setUrl] = useState(null)

  useEffect(() => {
    if (!file) {
      setUrl(null)
      return
    }
    const objectUrl = URL.createObjectURL(file)
    setUrl(objectUrl)
    return () => URL.revokeObjectURL(objectUrl)
  }, [file])

  return url
}

function App() {
  const [personFile, setPersonFile] = useState(null)
  const [clothFile, setClothFile] = useState(null)
  const [resultUrl, setResultUrl] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const personPreview = useObjectUrl(personFile)
  const clothPreview = useObjectUrl(clothFile)

  useEffect(() => {
    return () => {
      if (resultUrl) URL.revokeObjectURL(resultUrl)
    }
  }, [resultUrl])

  const canSubmit = personFile && clothFile && !loading

  const handleSubmit = async () => {
    setLoading(true)
    setError(null)
    try {
      const url = await requestTryOn(personFile, clothFile)
      setResultUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev)
        return url
      })
    } catch (err) {
      setError(err instanceof TryOnError ? err.message : 'Something went wrong. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-white dark:bg-gray-950">
      <div className="mx-auto max-w-3xl px-4 py-12">
        <header className="mb-10 text-center">
          <h1 className="text-3xl font-semibold text-gray-900 dark:text-white">SakuraVITON</h1>
          <p className="mt-2 text-gray-500 dark:text-gray-400">
            Upload a photo and a clothing item to see the virtual try-on result.
          </p>
        </header>

        <div className="grid grid-cols-1 gap-6 sm:grid-cols-2">
          <ImageUploader
            label="Person photo"
            file={personFile}
            previewUrl={personPreview}
            onFileSelect={setPersonFile}
          />
          <ImageUploader
            label="Clothing item"
            file={clothFile}
            previewUrl={clothPreview}
            onFileSelect={setClothFile}
          />
        </div>

        <div className="mt-8 flex justify-center">
          <button
            type="button"
            onClick={handleSubmit}
            disabled={!canSubmit}
            className="rounded-full bg-purple-600 px-8 py-3 font-medium text-white transition hover:bg-purple-700 disabled:cursor-not-allowed disabled:bg-gray-300 dark:disabled:bg-gray-700"
          >
            {loading ? 'Generating…' : 'Try it on'}
          </button>
        </div>

        {error && <p className="mt-4 text-center text-sm text-red-600 dark:text-red-400">{error}</p>}

        {resultUrl && (
          <div className="mt-10">
            <h2 className="mb-3 text-center text-lg font-medium text-gray-900 dark:text-white">Result</h2>
            <img
              src={resultUrl}
              alt="Try-on result"
              className="mx-auto max-h-[600px] rounded-xl border border-gray-200 dark:border-gray-800"
            />
          </div>
        )}
      </div>
    </div>
  )
}

export default App
