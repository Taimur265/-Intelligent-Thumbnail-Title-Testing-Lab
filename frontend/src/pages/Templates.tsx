import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Plus, Heart, Copy, Trash2, Search } from 'lucide-react'
import toast from 'react-hot-toast'
import { templatesApi } from '../services/api'
import type { Template } from '../types'
import clsx from 'clsx'

export default function Templates() {
  const queryClient = useQueryClient()
  const [includePublic, setIncludePublic] = useState(true)
  const [category, setCategory] = useState('')
  const [searchTerm, setSearchTerm] = useState('')

  const { data: templates, isLoading } = useQuery<Template[]>({
    queryKey: ['templates', includePublic, category],
    queryFn: async () => {
      const response = await templatesApi.list({
        include_public: includePublic,
        category: category || undefined,
      })
      return response.data
    },
  })

  const likeMutation = useMutation({
    mutationFn: (templateId: number) => templatesApi.like(templateId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['templates'] })
    },
  })

  const deleteMutation = useMutation({
    mutationFn: (templateId: number) => templatesApi.delete(templateId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['templates'] })
      toast.success('Template deleted')
    },
    onError: () => {
      toast.error('Failed to delete template')
    },
  })

  const categories = [
    { value: '', label: 'All Categories' },
    { value: 'gaming', label: 'Gaming' },
    { value: 'tutorial', label: 'Tutorial' },
    { value: 'vlog', label: 'Vlog' },
    { value: 'tech', label: 'Tech' },
    { value: 'entertainment', label: 'Entertainment' },
  ]

  const filteredTemplates = templates?.filter((t) =>
    t.name.toLowerCase().includes(searchTerm.toLowerCase())
  )

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Templates</h1>
          <p className="text-gray-500">Save and reuse your best thumbnail designs</p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex flex-wrap gap-4">
        <div className="flex-1 min-w-[200px]">
          <div className="relative">
            <Search
              size={18}
              className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
            />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="input pl-10"
              placeholder="Search templates..."
            />
          </div>
        </div>

        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="input w-auto"
        >
          {categories.map((cat) => (
            <option key={cat.value} value={cat.value}>
              {cat.label}
            </option>
          ))}
        </select>

        <label className="flex items-center gap-2 cursor-pointer">
          <input
            type="checkbox"
            checked={includePublic}
            onChange={(e) => setIncludePublic(e.target.checked)}
            className="h-4 w-4 text-primary-600 rounded"
          />
          <span className="text-sm text-gray-600">Include community templates</span>
        </label>
      </div>

      {/* Templates Grid */}
      {isLoading ? (
        <div className="text-center py-12 text-gray-500">Loading templates...</div>
      ) : filteredTemplates && filteredTemplates.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredTemplates.map((template) => (
            <div key={template.id} className="card group">
              {/* Preview */}
              <div className="aspect-video bg-gray-100 rounded-lg overflow-hidden mb-4 relative">
                {template.preview_url ? (
                  <img
                    src={template.preview_url}
                    alt={template.name}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center text-gray-400">
                    No preview
                  </div>
                )}

                {/* Overlay actions */}
                <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-50 transition-all flex items-center justify-center opacity-0 group-hover:opacity-100">
                  <button
                    onClick={() =>
                      templatesApi.apply(template.id, {}).then(() =>
                        toast.success('Template applied!')
                      )
                    }
                    className="btn btn-primary"
                  >
                    <Copy size={16} className="mr-2" />
                    Use Template
                  </button>
                </div>
              </div>

              {/* Info */}
              <div>
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="font-semibold text-gray-900">{template.name}</h3>
                    {template.category && (
                      <p className="text-sm text-gray-500">{template.category}</p>
                    )}
                  </div>
                  {template.is_public && (
                    <button
                      onClick={() => likeMutation.mutate(template.id)}
                      className="flex items-center gap-1 text-sm text-gray-500 hover:text-red-500"
                    >
                      <Heart
                        size={16}
                        className={template.likes > 0 ? 'fill-current text-red-500' : ''}
                      />
                      {template.likes}
                    </button>
                  )}
                </div>

                {/* Stats */}
                <div className="flex items-center gap-4 mt-3 text-xs text-gray-500">
                  <span>Used {template.usage_count}x</span>
                  {template.avg_ctr && (
                    <span>Avg CTR: {template.avg_ctr}%</span>
                  )}
                </div>

                {/* Tags */}
                {template.style_tags.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-3">
                    {template.style_tags.map((tag) => (
                      <span
                        key={tag}
                        className="px-2 py-0.5 bg-gray-100 rounded text-xs text-gray-600"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                )}

                {/* Actions */}
                {!template.is_public && (
                  <button
                    onClick={() => {
                      if (confirm('Delete this template?')) {
                        deleteMutation.mutate(template.id)
                      }
                    }}
                    className="mt-3 text-sm text-red-600 hover:text-red-500 flex items-center"
                  >
                    <Trash2 size={14} className="mr-1" />
                    Delete
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <p className="text-gray-500 mb-4">No templates found</p>
          <p className="text-sm text-gray-400">
            Save your winning thumbnails as templates from the editor
          </p>
        </div>
      )}
    </div>
  )
}
