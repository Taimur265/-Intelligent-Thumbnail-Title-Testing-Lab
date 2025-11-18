import { useQuery } from '@tanstack/react-query'
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts'
import {
  TrendingUp,
  TrendingDown,
  Target,
  Eye,
  MousePointer,
} from 'lucide-react'
import { analyticsAPI } from '../services/api'

const COLORS = ['#0ea5e9', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6']

export default function Analytics() {
  const { data: summary } = useQuery({
    queryKey: ['analytics-summary'],
    queryFn: () => analyticsAPI.getSummary().then((res) => res.data),
  })

  const { data: trends } = useQuery({
    queryKey: ['analytics-trends'],
    queryFn: () => analyticsAPI.getTrends(30).then((res) => res.data),
  })

  const { data: elements } = useQuery({
    queryKey: ['element-performance'],
    queryFn: () => analyticsAPI.getElementPerformance().then((res) => res.data),
  })

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
        <p className="text-gray-600 mt-1">
          Track your thumbnail performance and optimize for higher CTR.
        </p>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Avg CTR</p>
              <p className="text-2xl font-bold">
                {trends?.average_ctr || 0}%
              </p>
            </div>
            <div className="p-2 bg-primary-100 rounded-lg">
              <Target className="w-6 h-6 text-primary-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Total Tests</p>
              <p className="text-2xl font-bold">
                {summary?.thumbnail_tests?.total || 0}
              </p>
            </div>
            <div className="p-2 bg-green-100 rounded-lg">
              <Eye className="w-6 h-6 text-green-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Active Tests</p>
              <p className="text-2xl font-bold">
                {summary?.thumbnail_tests?.active || 0}
              </p>
            </div>
            <div className="p-2 bg-yellow-100 rounded-lg">
              <TrendingUp className="w-6 h-6 text-yellow-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500">Completed</p>
              <p className="text-2xl font-bold">
                {summary?.thumbnail_tests?.completed || 0}
              </p>
            </div>
            <div className="p-2 bg-purple-100 rounded-lg">
              <MousePointer className="w-6 h-6 text-purple-600" />
            </div>
          </div>
        </div>
      </div>

      {/* CTR Trends Chart */}
      <div className="card">
        <h3 className="font-semibold mb-4">CTR Trends (Last 30 Days)</h3>
        <div className="h-64">
          {trends?.trends?.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={trends.trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis
                  dataKey="week"
                  tick={{ fontSize: 12 }}
                  tickLine={false}
                />
                <YAxis
                  tick={{ fontSize: 12 }}
                  tickLine={false}
                  axisLine={false}
                />
                <Tooltip
                  contentStyle={{
                    borderRadius: '8px',
                    border: 'none',
                    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                  }}
                />
                <Line
                  type="monotone"
                  dataKey="ctr"
                  stroke="#0ea5e9"
                  strokeWidth={2}
                  dot={{ fill: '#0ea5e9', strokeWidth: 2 }}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-full text-gray-500">
              No data available
            </div>
          )}
        </div>
      </div>

      {/* Element Performance */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="font-semibold mb-4">Top Performing Elements</h3>
          {elements?.elements?.length > 0 ? (
            <div className="space-y-3">
              {elements.elements.slice(0, 5).map((element, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between p-3 bg-gray-50 rounded-lg"
                >
                  <div>
                    <p className="font-medium text-gray-900">
                      {element.element_value}
                    </p>
                    <p className="text-sm text-gray-500">
                      {element.element_type} • {element.usage_count} uses
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="font-bold text-primary-600">
                      {element.avg_ctr}%
                    </p>
                    <p className="text-xs text-gray-500">avg CTR</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              Complete more tests to see element performance
            </div>
          )}
        </div>

        <div className="card">
          <h3 className="font-semibold mb-4">Test Distribution</h3>
          <div className="h-48">
            {summary ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={[
                      {
                        name: 'Active',
                        value: summary.thumbnail_tests?.active || 0,
                      },
                      {
                        name: 'Completed',
                        value: summary.thumbnail_tests?.completed || 0,
                      },
                      {
                        name: 'Draft',
                        value:
                          (summary.thumbnail_tests?.total || 0) -
                          (summary.thumbnail_tests?.active || 0) -
                          (summary.thumbnail_tests?.completed || 0),
                      },
                    ]}
                    cx="50%"
                    cy="50%"
                    innerRadius={40}
                    outerRadius={80}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {COLORS.slice(0, 3).map((color, index) => (
                      <Cell key={`cell-${index}`} fill={color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-full text-gray-500">
                No data available
              </div>
            )}
          </div>
          <div className="flex justify-center gap-4 mt-2">
            <div className="flex items-center">
              <div className="w-3 h-3 rounded-full bg-primary-500 mr-2"></div>
              <span className="text-sm text-gray-600">Active</span>
            </div>
            <div className="flex items-center">
              <div className="w-3 h-3 rounded-full bg-green-500 mr-2"></div>
              <span className="text-sm text-gray-600">Completed</span>
            </div>
            <div className="flex items-center">
              <div className="w-3 h-3 rounded-full bg-yellow-500 mr-2"></div>
              <span className="text-sm text-gray-600">Draft</span>
            </div>
          </div>
        </div>
      </div>

      {/* Impressions & Clicks */}
      <div className="card">
        <h3 className="font-semibold mb-4">Weekly Performance</h3>
        <div className="h-64">
          {trends?.trends?.length > 0 ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={trends.trends}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis
                  dataKey="week"
                  tick={{ fontSize: 12 }}
                  tickLine={false}
                />
                <YAxis
                  tick={{ fontSize: 12 }}
                  tickLine={false}
                  axisLine={false}
                />
                <Tooltip
                  contentStyle={{
                    borderRadius: '8px',
                    border: 'none',
                    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                  }}
                />
                <Bar dataKey="impressions" fill="#0ea5e9" name="Impressions" />
                <Bar dataKey="clicks" fill="#10b981" name="Clicks" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex items-center justify-center h-full text-gray-500">
              No data available
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
