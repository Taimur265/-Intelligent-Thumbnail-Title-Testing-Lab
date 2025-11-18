import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  Plus,
  Play,
  Pause,
  Trophy,
  Trash2,
  BarChart2,
  Clock,
} from 'lucide-react'
import { testAPI } from '../services/api'
import { format } from 'date-fns'

export default function Tests() {
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [newTest, setNewTest] = useState({
    name: '',
    video_id: '',
    video_title: '',
    duration_hours: 48,
  })
  const queryClient = useQueryClient()

  const { data: tests, isLoading } = useQuery({
    queryKey: ['thumbnail-tests'],
    queryFn: () => testAPI.listThumbnailTests().then((res) => res.data),
  })

  const createMutation = useMutation({
    mutationFn: testAPI.createThumbnailTest,
    onSuccess: () => {
      queryClient.invalidateQueries(['thumbnail-tests'])
      setShowCreateModal(false)
      setNewTest({ name: '', video_id: '', video_title: '', duration_hours: 48 })
      toast.success('Test created!')
    },
    onError: () => toast.error('Failed to create test'),
  })

  const startMutation = useMutation({
    mutationFn: testAPI.startTest,
    onSuccess: () => {
      queryClient.invalidateQueries(['thumbnail-tests'])
      toast.success('Test started!')
    },
    onError: () => toast.error('Failed to start test'),
  })

  const endMutation = useMutation({
    mutationFn: testAPI.endTest,
    onSuccess: () => {
      queryClient.invalidateQueries(['thumbnail-tests'])
      toast.success('Test ended!')
    },
    onError: () => toast.error('Failed to end test'),
  })

  const deleteMutation = useMutation({
    mutationFn: testAPI.deleteTest,
    onSuccess: () => {
      queryClient.invalidateQueries(['thumbnail-tests'])
      toast.success('Test deleted!')
    },
    onError: () => toast.error('Failed to delete test'),
  })

  const handleCreateTest = (e) => {
    e.preventDefault()
    createMutation.mutate(newTest)
  }

  const getStatusColor = (status) => {
    switch (status) {
      case 'active':
        return 'bg-green-100 text-green-700'
      case 'completed':
        return 'bg-blue-100 text-blue-700'
      case 'paused':
        return 'bg-yellow-100 text-yellow-700'
      default:
        return 'bg-gray-100 text-gray-700'
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">A/B Tests</h1>
          <p className="text-gray-600 mt-1">
            Create and manage thumbnail A/B tests
          </p>
        </div>
        <button
          onClick={() => setShowCreateModal(true)}
          className="btn btn-primary flex items-center"
        >
          <Plus className="w-4 h-4 mr-2" />
          New Test
        </button>
      </div>

      {isLoading ? (
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
        </div>
      ) : tests?.length > 0 ? (
        <div className="space-y-4">
          {tests.map((test) => (
            <div key={test.id} className="card">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-semibold text-gray-900">{test.name}</h3>
                  {test.video_title && (
                    <p className="text-sm text-gray-500 mt-1">
                      {test.video_title}
                    </p>
                  )}
                  <div className="flex items-center gap-4 mt-2">
                    <span
                      className={`px-2 py-1 text-xs rounded-full ${getStatusColor(
                        test.status
                      )}`}
                    >
                      {test.status}
                    </span>
                    <span className="text-sm text-gray-500 flex items-center">
                      <Clock className="w-3 h-3 mr-1" />
                      {test.duration_hours}h
                    </span>
                    <span className="text-sm text-gray-500">
                      {test.variants?.length || 0} variants
                    </span>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  {test.status === 'draft' && (
                    <button
                      onClick={() => startMutation.mutate(test.id)}
                      className="p-2 text-green-600 hover:bg-green-50 rounded-lg"
                      title="Start test"
                    >
                      <Play className="w-4 h-4" />
                    </button>
                  )}
                  {test.status === 'active' && (
                    <button
                      onClick={() => endMutation.mutate(test.id)}
                      className="p-2 text-blue-600 hover:bg-blue-50 rounded-lg"
                      title="End test"
                    >
                      <Trophy className="w-4 h-4" />
                    </button>
                  )}
                  <button
                    onClick={() => deleteMutation.mutate(test.id)}
                    className="p-2 text-red-600 hover:bg-red-50 rounded-lg"
                    title="Delete test"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>

              {/* Variants Preview */}
              {test.variants?.length > 0 && (
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <div className="grid grid-cols-4 gap-3">
                    {test.variants.map((variant) => (
                      <div key={variant.id} className="relative">
                        <div className="aspect-video bg-gray-100 rounded overflow-hidden">
                          {variant.image_url && (
                            <img
                              src={variant.image_url}
                              alt={`Variant ${variant.variant_name}`}
                              className="w-full h-full object-cover"
                            />
                          )}
                        </div>
                        <div className="absolute top-1 left-1 px-1.5 py-0.5 bg-black bg-opacity-75 text-white text-xs rounded">
                          {variant.variant_name}
                        </div>
                        {variant.is_winner && (
                          <div className="absolute top-1 right-1">
                            <Trophy className="w-4 h-4 text-yellow-500" />
                          </div>
                        )}
                        {variant.actual_ctr && (
                          <p className="text-xs text-center mt-1 text-gray-600">
                            CTR: {variant.actual_ctr}%
                          </p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="card text-center py-12">
          <BarChart2 className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            No tests yet
          </h3>
          <p className="text-gray-500 mb-4">
            Create your first A/B test to start optimizing thumbnails
          </p>
          <button
            onClick={() => setShowCreateModal(true)}
            className="btn btn-primary"
          >
            Create Test
          </button>
        </div>
      )}

      {/* Create Modal */}
      {showCreateModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-xl p-6 w-full max-w-md">
            <h2 className="text-xl font-bold mb-4">Create New Test</h2>
            <form onSubmit={handleCreateTest} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Test Name
                </label>
                <input
                  type="text"
                  value={newTest.name}
                  onChange={(e) =>
                    setNewTest({ ...newTest, name: e.target.value })
                  }
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Video ID (optional)
                </label>
                <input
                  type="text"
                  value={newTest.video_id}
                  onChange={(e) =>
                    setNewTest({ ...newTest, video_id: e.target.value })
                  }
                  className="input"
                  placeholder="YouTube video ID"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Duration (hours)
                </label>
                <input
                  type="number"
                  value={newTest.duration_hours}
                  onChange={(e) =>
                    setNewTest({
                      ...newTest,
                      duration_hours: parseInt(e.target.value),
                    })
                  }
                  className="input"
                  min="1"
                  max="168"
                />
              </div>
              <div className="flex gap-3 mt-6">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="btn btn-secondary flex-1"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={createMutation.isPending}
                  className="btn btn-primary flex-1"
                >
                  {createMutation.isPending ? 'Creating...' : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
