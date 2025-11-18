import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import toast from 'react-hot-toast'
import {
  Upload,
  Wand2,
  Type,
  Palette,
  Scissors,
  Download,
  BarChart,
  Loader2,
} from 'lucide-react'
import { thumbnailAPI, predictionAPI } from '../services/api'

export default function Editor() {
  const [image, setImage] = useState(null)
  const [imageData, setImageData] = useState(null)
  const [processing, setProcessing] = useState(false)
  const [prediction, setPrediction] = useState(null)
  const [textOverlay, setTextOverlay] = useState({
    text: '',
    position: 'bottom',
    fontSize: 48,
    color: '#FFFFFF',
  })

  const onDrop = useCallback(async (acceptedFiles) => {
    const file = acceptedFiles[0]
    if (!file) return

    // Show preview
    const reader = new FileReader()
    reader.onload = (e) => {
      setImage(e.target.result)
      setImageData(e.target.result)
      setPrediction(null)
    }
    reader.readAsDataURL(file)
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'image/*': [] },
    maxFiles: 1,
  })

  const handlePredictCTR = async () => {
    if (!imageData) return

    setProcessing(true)
    try {
      const response = await predictionAPI.predictCTR({
        image_data: imageData,
      })
      setPrediction(response.data)
      toast.success('CTR prediction complete!')
    } catch (error) {
      toast.error('Failed to predict CTR')
    } finally {
      setProcessing(false)
    }
  }

  const handleAddText = async () => {
    if (!imageData || !textOverlay.text) return

    setProcessing(true)
    try {
      const response = await thumbnailAPI.addText({
        image_data: imageData,
        text: textOverlay.text,
        position: textOverlay.position,
        font_size: textOverlay.fontSize,
        font_color: textOverlay.color,
      })
      setImage(`data:image/png;base64,${response.data.processed_image}`)
      setImageData(`data:image/png;base64,${response.data.processed_image}`)
      toast.success('Text added!')
    } catch (error) {
      toast.error('Failed to add text')
    } finally {
      setProcessing(false)
    }
  }

  const handleColorGrade = async (preset) => {
    if (!imageData) return

    setProcessing(true)
    try {
      const response = await thumbnailAPI.colorGrade(imageData, preset)
      setImage(`data:image/png;base64,${response.data.processed_image}`)
      setImageData(`data:image/png;base64,${response.data.processed_image}`)
      toast.success(`Applied ${preset} preset!`)
    } catch (error) {
      toast.error('Failed to apply color grade')
    } finally {
      setProcessing(false)
    }
  }

  const handleRemoveBackground = async () => {
    if (!imageData) return

    setProcessing(true)
    try {
      const response = await thumbnailAPI.removeBackground(imageData)
      setImage(`data:image/png;base64,${response.data.processed_image}`)
      setImageData(`data:image/png;base64,${response.data.processed_image}`)
      toast.success('Background removed!')
    } catch (error) {
      toast.error('Failed to remove background')
    } finally {
      setProcessing(false)
    }
  }

  const handleResizeYouTube = async () => {
    if (!imageData) return

    setProcessing(true)
    try {
      const response = await thumbnailAPI.resizeForYouTube(imageData)
      setImage(`data:image/png;base64,${response.data.processed_image}`)
      setImageData(`data:image/png;base64,${response.data.processed_image}`)
      toast.success('Resized to 1280x720!')
    } catch (error) {
      toast.error('Failed to resize')
    } finally {
      setProcessing(false)
    }
  }

  const handleDownload = () => {
    if (!image) return

    const link = document.createElement('a')
    link.href = image
    link.download = 'thumbnail.png'
    link.click()
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Thumbnail Editor</h1>
        <p className="text-gray-600 mt-1">
          Create and optimize your thumbnails with AI-powered tools.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Canvas */}
        <div className="lg:col-span-2 space-y-4">
          {!image ? (
            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-colors ${
                isDragActive
                  ? 'border-primary-500 bg-primary-50'
                  : 'border-gray-300 hover:border-gray-400'
              }`}
            >
              <input {...getInputProps()} />
              <Upload className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600">
                Drag and drop an image, or click to select
              </p>
              <p className="text-sm text-gray-400 mt-2">
                PNG, JPG up to 10MB
              </p>
            </div>
          ) : (
            <div className="card p-4">
              <div className="relative aspect-video bg-gray-100 rounded-lg overflow-hidden">
                <img
                  src={image}
                  alt="Thumbnail preview"
                  className="w-full h-full object-contain"
                />
                {processing && (
                  <div className="absolute inset-0 flex items-center justify-center bg-black bg-opacity-50">
                    <Loader2 className="w-8 h-8 text-white animate-spin" />
                  </div>
                )}
              </div>

              <div className="flex gap-2 mt-4">
                <button
                  onClick={handleDownload}
                  className="btn btn-secondary flex items-center"
                >
                  <Download className="w-4 h-4 mr-2" />
                  Download
                </button>
                <button
                  onClick={() => {
                    setImage(null)
                    setImageData(null)
                    setPrediction(null)
                  }}
                  className="btn btn-secondary"
                >
                  Clear
                </button>
              </div>
            </div>
          )}

          {/* Prediction Results */}
          {prediction && (
            <div className="card">
              <h3 className="font-semibold mb-4">CTR Prediction</h3>
              <div className="grid grid-cols-2 gap-4 mb-4">
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-500">Predicted CTR</p>
                  <p className="text-2xl font-bold text-primary-600">
                    {prediction.predicted_ctr}%
                  </p>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-500">Confidence</p>
                  <p className="text-2xl font-bold">
                    {(prediction.confidence * 100).toFixed(0)}%
                  </p>
                </div>
              </div>

              {prediction.improvement_suggestions?.length > 0 && (
                <div>
                  <p className="text-sm font-medium text-gray-700 mb-2">
                    Suggestions
                  </p>
                  <ul className="space-y-2">
                    {prediction.improvement_suggestions.map((suggestion, i) => (
                      <li
                        key={i}
                        className="text-sm text-gray-600 flex items-start"
                      >
                        <span className="text-primary-500 mr-2">•</span>
                        {suggestion}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Tools Panel */}
        <div className="space-y-4">
          {/* Predict CTR */}
          <div className="card">
            <h3 className="font-semibold mb-3 flex items-center">
              <BarChart className="w-4 h-4 mr-2" />
              Predict CTR
            </h3>
            <button
              onClick={handlePredictCTR}
              disabled={!imageData || processing}
              className="btn btn-primary w-full"
            >
              <Wand2 className="w-4 h-4 mr-2" />
              Analyze Thumbnail
            </button>
          </div>

          {/* Text Overlay */}
          <div className="card">
            <h3 className="font-semibold mb-3 flex items-center">
              <Type className="w-4 h-4 mr-2" />
              Text Overlay
            </h3>
            <div className="space-y-3">
              <input
                type="text"
                placeholder="Enter text..."
                value={textOverlay.text}
                onChange={(e) =>
                  setTextOverlay({ ...textOverlay, text: e.target.value })
                }
                className="input"
              />
              <select
                value={textOverlay.position}
                onChange={(e) =>
                  setTextOverlay({ ...textOverlay, position: e.target.value })
                }
                className="input"
              >
                <option value="top">Top</option>
                <option value="center">Center</option>
                <option value="bottom">Bottom</option>
              </select>
              <div className="flex gap-2">
                <input
                  type="number"
                  value={textOverlay.fontSize}
                  onChange={(e) =>
                    setTextOverlay({
                      ...textOverlay,
                      fontSize: parseInt(e.target.value),
                    })
                  }
                  className="input w-20"
                  min="12"
                  max="120"
                />
                <input
                  type="color"
                  value={textOverlay.color}
                  onChange={(e) =>
                    setTextOverlay({ ...textOverlay, color: e.target.value })
                  }
                  className="h-10 w-10 rounded cursor-pointer"
                />
              </div>
              <button
                onClick={handleAddText}
                disabled={!imageData || !textOverlay.text || processing}
                className="btn btn-secondary w-full"
              >
                Add Text
              </button>
            </div>
          </div>

          {/* Color Grading */}
          <div className="card">
            <h3 className="font-semibold mb-3 flex items-center">
              <Palette className="w-4 h-4 mr-2" />
              Color Presets
            </h3>
            <div className="grid grid-cols-2 gap-2">
              {['vibrant', 'dramatic', 'warm', 'cool'].map((preset) => (
                <button
                  key={preset}
                  onClick={() => handleColorGrade(preset)}
                  disabled={!imageData || processing}
                  className="btn btn-secondary text-sm capitalize"
                >
                  {preset}
                </button>
              ))}
            </div>
          </div>

          {/* Other Tools */}
          <div className="card">
            <h3 className="font-semibold mb-3 flex items-center">
              <Scissors className="w-4 h-4 mr-2" />
              Tools
            </h3>
            <div className="space-y-2">
              <button
                onClick={handleRemoveBackground}
                disabled={!imageData || processing}
                className="btn btn-secondary w-full text-sm"
              >
                Remove Background
              </button>
              <button
                onClick={handleResizeYouTube}
                disabled={!imageData || processing}
                className="btn btn-secondary w-full text-sm"
              >
                Resize to 1280x720
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
