import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  Plus,
  Search,
  Star,
  Users,
  Trash2,
  Copy,
  Palette,
} from 'lucide-react'
import { templateAPI } from '../services/api'

export default function Templates() {
  const [activeTab, setActiveTab] = useState('my')
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedCategory, setSelectedCategory] = useState('')
  const queryClient = useQueryClient()

  const { data: myTemplates, isLoading: loadingMy } = useQuery({
    queryKey: ['templates', 'my'],
    queryFn: () =>
      templateAPI.list({ include_public: false }).then((res) => res.data),
    enabled: activeTab === 'my',
  })

  const { data: communityTemplates, isLoading: loadingCommunity } = useQuery({
    queryKey: ['templates', 'community', selectedCategory],
    queryFn: () =>
      templateAPI
        .browseCommunity({ category: selectedCategory || undefined })
        .then((res) => res.data),
    enabled: activeTab === 'community',
  })

  const { data: brandKits } = useQuery({
    queryKey: ['brand-kits'],
    queryFn: () => templateAPI.listBrandKits().then((res) => res.data),
  })

  const deleteMutation = useMutation({
    mutationFn: templateAPI.delete,
    onSuccess: () => {
      queryClient.invalidateQueries(['templates'])
      toast.success('Template deleted')
    },
    onError: () => toast.error('Failed to delete template'),
  })

  const useMutation_ = useMutation({
    mutationFn: templateAPI.use,
    onSuccess: () => {
      toast.success('Template loaded')
    },
    onError: () => toast.error('Failed to load template'),
  })

  const categories = [
    'gaming',
    'vlog',
    'tutorial',
    'music',
    'tech',
    'food',
    'travel',
  ]

  const templates = activeTab === 'my' ? myTemplates : communityTemplates?.templates
  const isLoading = activeTab === 'my' ? loadingMy : loadingCommunity

  const filteredTemplates = templates?.filter(
    (t) =>
      t.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      t.description?.toLowerCase().includes(searchQuery.toLowerCase())
  )

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Templates</h1>
          <p className="text-gray-600 mt-1">
            Save and reuse your winning thumbnail designs.
          </p>
        </div>
        <button className="btn btn-primary flex items-center">
          <Plus className="w-4 h-4 mr-2" />
          New Template
        </button>
      </div>

      {/* Tabs and Search */}
      <div className="flex flex-col sm:flex-row gap-4">
        <div className="flex gap-2">
          <button
            onClick={() => setActiveTab('my')}
            className={`px-4 py-2 rounded-lg text-sm font-medium ${
              activeTab === 'my'
                ? 'bg-primary-100 text-primary-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            My Templates
          </button>
          <button
            onClick={() => setActiveTab('community')}
            className={`px-4 py-2 rounded-lg text-sm font-medium flex items-center ${
              activeTab === 'community'
                ? 'bg-primary-100 text-primary-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            <Users className="w-4 h-4 mr-1" />
            Community
          </button>
        </div>

        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Search templates..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="input pl-10"
          />
        </div>

        {activeTab === 'community' && (
          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
            className="input w-auto"
          >
            <option value="">All Categories</option>
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat.charAt(0).toUpperCase() + cat.slice(1)}
              </option>
            ))}
          </select>
        )}
      </div>

      {/* Templates Grid */}
      {isLoading ? (
        <div className="text-center py-12">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
        </div>
      ) : filteredTemplates?.length > 0 ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredTemplates.map((template) => (
            <div key={template.id} className="card group">
              {/* Preview */}
              <div className="aspect-video bg-gray-100 rounded-lg mb-4 overflow-hidden">
                {template.preview_url ? (
                  <img
                    src={template.preview_url}
                    alt={template.name}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <Palette className="w-8 h-8 text-gray-400" />
                  </div>
                )}
              </div>

              {/* Info */}
              <div>
                <div className="flex items-start justify-between">
                  <h3 className="font-semibold text-gray-900">{template.name}</h3>
                  {template.is_featured && (
                    <Star className="w-4 h-4 text-yellow-500 fill-current" />
                  )}
                </div>
                {template.description && (
                  <p className="text-sm text-gray-500 mt-1 line-clamp-2">
                    {template.description}
                  </p>
                )}

                <div className="flex items-center gap-2 mt-3">
                  {template.category && (
                    <span className="px-2 py-1 text-xs bg-gray-100 rounded">
                      {template.category}
                    </span>
                  )}
                  {template.style && (
                    <span className="px-2 py-1 text-xs bg-gray-100 rounded">
                      {template.style}
                    </span>
                  )}
                </div>

                <div className="flex items-center justify-between mt-4 pt-4 border-t border-gray-100">
                  <span className="text-sm text-gray-500">
                    {template.usage_count} uses
                  </span>
                  <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                    <button
                      onClick={() => useMutation_.mutate(template.id)}
                      className="p-1.5 text-primary-600 hover:bg-primary-50 rounded"
                      title="Use template"
                    >
                      <Copy className="w-4 h-4" />
                    </button>
                    {activeTab === 'my' && (
                      <button
                        onClick={() => deleteMutation.mutate(template.id)}
                        className="p-1.5 text-red-600 hover:bg-red-50 rounded"
                        title="Delete template"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    )}
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="card text-center py-12">
          <Palette className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            {activeTab === 'my' ? 'No templates yet' : 'No templates found'}
          </h3>
          <p className="text-gray-500">
            {activeTab === 'my'
              ? 'Save your winning thumbnails as templates'
              : 'Try adjusting your search or filters'}
          </p>
        </div>
      )}

      {/* Brand Kits Section */}
      {activeTab === 'my' && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold">Brand Kits</h3>
            <button className="text-sm text-primary-600 hover:underline">
              Create Kit
            </button>
          </div>

          {brandKits?.length > 0 ? (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              {brandKits.map((kit) => (
                <div
                  key={kit.id}
                  className="p-4 border border-gray-200 rounded-lg"
                >
                  <div className="flex items-center gap-2 mb-2">
                    {kit.primary_color && (
                      <div
                        className="w-4 h-4 rounded-full"
                        style={{ backgroundColor: kit.primary_color }}
                      />
                    )}
                    {kit.secondary_color && (
                      <div
                        className="w-4 h-4 rounded-full"
                        style={{ backgroundColor: kit.secondary_color }}
                      />
                    )}
                    {kit.accent_color && (
                      <div
                        className="w-4 h-4 rounded-full"
                        style={{ backgroundColor: kit.accent_color }}
                      />
                    )}
                  </div>
                  <p className="font-medium text-sm">{kit.name}</p>
                  {kit.is_default && (
                    <span className="text-xs text-primary-600">Default</span>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-gray-500">
              No brand kits yet. Create one to maintain consistent branding.
            </p>
          )}
        </div>
      )}
    </div>
  )
}
