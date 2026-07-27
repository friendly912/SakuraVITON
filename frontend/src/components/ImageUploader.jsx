export default function ImageUploader({ label, file, previewUrl, onFileSelect }) {
  const inputId = `upload-${label.replace(/\s+/g, '-').toLowerCase()}`

  const handleChange = (event) => {
    const selected = event.target.files?.[0]
    if (selected) onFileSelect(selected)
  }

  return (
    <div className="flex flex-col items-center gap-2">
      <label
        htmlFor={inputId}
        className="flex h-64 w-full cursor-pointer flex-col items-center justify-center overflow-hidden rounded-xl border-2 border-dashed border-gray-300 bg-gray-50 transition hover:border-purple-400 hover:bg-purple-50 dark:border-gray-700 dark:bg-gray-900 dark:hover:border-purple-500"
      >
        {previewUrl ? (
          <img src={previewUrl} alt={label} className="h-full w-full object-contain" />
        ) : (
          <span className="px-4 text-center text-sm text-gray-500 dark:text-gray-400">
            Click to upload {label}
          </span>
        )}
      </label>
      <input
        id={inputId}
        type="file"
        accept="image/png,image/jpeg,image/webp"
        className="hidden"
        onChange={handleChange}
      />
      <span className="text-sm font-medium text-gray-700 dark:text-gray-300">{label}</span>
      {file && <span className="text-xs text-gray-400">{file.name}</span>}
    </div>
  )
}
