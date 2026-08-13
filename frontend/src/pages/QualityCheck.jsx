import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { useMutation } from '@tanstack/react-query'
import { Camera, Upload, AlertTriangle } from 'lucide-react'
import toast from 'react-hot-toast'
import { qualityService } from '@/services/services'

export default function QualityCheck() {
  const [crop, setCrop] = useState('Cotton')
  const [preview, setPreview] = useState(null)
  const [file, setFile] = useState(null)

  const { mutate, data: result, isPending } = useMutation({
    mutationFn: (fd) => qualityService.assess(fd),
    onError: (err) => toast.error(err.response?.data?.detail || 'Quality check failed.'),
  })

  const onDrop = useCallback((acceptedFiles) => {
    const f = acceptedFiles[0]
    if (!f) return
    setFile(f)
    setPreview(URL.createObjectURL(f))
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/jpeg': [], 'image/png': [], 'image/webp': [] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  })

  const handleAssess = () => {
    if (!file) { toast.error('Please upload an image first.'); return }
    const fd = new FormData()
    fd.append('file', file)
    fd.append('crop_name', crop)
    mutate(fd)
  }

  const gradeColors = { A: 'text-green-700 bg-green-100', B: 'text-blue-700 bg-blue-100', C: 'text-amber-700 bg-amber-100' }

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div>
        <h1 className="text-xl font-bold text-gray-900">Crop Quality Check</h1>
        <p className="text-sm text-gray-400">Upload a crop image for AI-assisted quality grading</p>
      </div>

      <div className="demo-banner flex items-center gap-2">
        <AlertTriangle size={12} />
        ⚠️ AI-assisted visual estimation only. Official grading/testing may be required for commercial transactions.
      </div>

      {/* Crop selector */}
      <div className="flex gap-3">
        {['Cotton', 'Groundnut'].map(c => (
          <button key={c} onClick={() => setCrop(c)}
            className={`px-4 py-2 rounded-lg text-sm font-medium border ${crop === c ? 'bg-green-600 text-white border-green-600' : 'bg-white border-gray-200 text-gray-700'}`}>
            {c}
          </button>
        ))}
      </div>

      {/* Dropzone */}
      <div
        {...getRootProps()}
        className={`card border-2 border-dashed cursor-pointer text-center py-10 transition-colors ${isDragActive ? 'border-green-400 bg-green-50' : 'border-gray-200 hover:border-gray-300'}`}
      >
        <input {...getInputProps()} />
        {preview ? (
          <img src={preview} alt="Preview" className="max-h-48 mx-auto rounded-lg object-contain" />
        ) : (
          <div className="text-gray-400">
            <Upload size={32} className="mx-auto mb-2" />
            <p className="text-sm font-medium">Drag & drop or click to upload crop image</p>
            <p className="text-xs mt-1">JPEG, PNG, WebP · Max 10MB</p>
          </div>
        )}
      </div>

      <button onClick={handleAssess} disabled={isPending || !file} className="btn-primary flex items-center gap-2">
        <Camera size={16} />
        {isPending ? 'Analyzing...' : 'Assess Quality'}
      </button>

      {/* Result */}
      {result && (
        <div className="card space-y-4">
          <div className="flex items-center justify-between">
            <p className="font-semibold text-gray-800">Quality Assessment Result</p>
            <span className={`text-lg font-extrabold px-3 py-1 rounded-lg ${gradeColors[result.grade] || 'text-gray-700 bg-gray-100'}`}>
              Grade {result.grade}
            </span>
          </div>
          <div className="flex items-center gap-2">
            <div className="flex-1 bg-gray-100 rounded-full h-2">
              <div
                className="bg-green-500 h-2 rounded-full"
                style={{ width: `${Math.round(result.confidence * 100)}%` }}
              />
            </div>
            <span className="text-sm font-semibold text-gray-700">{Math.round(result.confidence * 100)}%</span>
          </div>
          <div>
            <p className="text-sm font-semibold text-gray-700 mb-2">Observations:</p>
            {result.observations?.map((obs, i) => (
              <p key={i} className="text-sm text-gray-600">• {obs}</p>
            ))}
          </div>
          <div className="bg-blue-50 rounded-lg p-3">
            <p className="text-sm font-semibold text-blue-800 mb-1">Recommended Action</p>
            <p className="text-sm text-blue-700">{result.recommended_action}</p>
          </div>
          <p className="text-xs text-gray-400 italic">{result.disclaimer}</p>
        </div>
      )}
    </div>
  )
}
