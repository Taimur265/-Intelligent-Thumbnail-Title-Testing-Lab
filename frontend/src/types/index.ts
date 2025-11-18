export interface User {
  id: number
  email: string
  username: string
  subscription_tier: string
  test_credits: number
  youtube_channel_id?: string
  brand_kit: Record<string, unknown>
}

export interface ThumbnailTest {
  id: number
  user_id: number
  name: string
  description?: string
  video_id?: string
  video_title?: string
  test_type: 'ab' | 'multivariate'
  status: 'draft' | 'active' | 'paused' | 'completed' | 'cancelled'
  start_date?: string
  end_date?: string
  rotation_interval_hours: number
  winner_variant_id?: number
  statistical_significance?: number
  confidence_level?: number
  segments: Record<string, unknown>
  created_at: string
  updated_at: string
  variants: ThumbnailVariant[]
}

export interface ThumbnailVariant {
  id: number
  test_id: number
  name: string
  position: number
  image_url: string
  thumbnail_url?: string
  elements: ThumbnailElements
  predicted_ctr?: number
  prediction_confidence?: number
  improvement_suggestions: ImprovementSuggestion[]
  impressions: number
  clicks: number
  actual_ctr?: number
  is_winner: boolean
  is_control: boolean
  created_at: string
}

export interface ThumbnailElements {
  faces?: FaceElement[]
  text?: TextElement[]
  colors?: ColorAnalysis
  objects?: string[]
}

export interface FaceElement {
  bbox: number[]
  size_ratio: number
  position: string
}

export interface TextElement {
  content: string
  position: string
  style: Record<string, unknown>
}

export interface ColorAnalysis {
  dominant: string
  brightness: number
  saturation: number
}

export interface ImprovementSuggestion {
  type: string
  priority: 'high' | 'medium' | 'low'
  message: string
  potential_improvement: number
}

export interface CTRPrediction {
  predicted_ctr: number
  confidence: number
  improvement_suggestions: ImprovementSuggestion[]
  element_scores: Record<string, number>
  comparison_to_average: number
}

export interface TitleTest {
  id: number
  user_id: number
  name: string
  description?: string
  video_id?: string
  test_type: 'ab' | 'multivariate'
  status: 'draft' | 'active' | 'paused' | 'completed' | 'cancelled'
  start_date?: string
  end_date?: string
  rotation_interval_hours: number
  winner_variant_id?: number
  statistical_significance?: number
  created_at: string
  updated_at: string
  variants: TitleVariant[]
}

export interface TitleVariant {
  id: number
  test_id: number
  name: string
  title_text: string
  character_count: number
  keywords: string[]
  emotion_scores: EmotionScores
  readability_score?: number
  seo_score?: number
  predicted_ctr?: number
  prediction_confidence?: number
  impressions: number
  clicks: number
  actual_ctr?: number
  is_winner: boolean
  is_control: boolean
  created_at: string
}

export interface EmotionScores {
  curiosity?: number
  urgency?: number
  excitement?: number
  value?: number
  negative?: number
}

export interface Template {
  id: number
  user_id: number
  name: string
  description?: string
  category?: string
  preview_url: string
  thumbnail_url?: string
  elements_config: Record<string, unknown>
  uses_brand_kit: boolean
  usage_count: number
  avg_ctr?: number
  is_public: boolean
  likes: number
  tags: string[]
  style_tags: string[]
  created_at: string
  updated_at: string
}

export interface DashboardStats {
  active_tests: {
    thumbnails: number
    titles: number
  }
  completed_tests: number
  total_impressions: number
  total_clicks: number
  average_ctr: number
}

export interface TestPerformance {
  test_id: number
  test_name: string
  status: string
  variants: VariantPerformance[]
  statistical_significance: StatisticalSignificance
  winner_id?: number
}

export interface VariantPerformance {
  id: number
  name: string
  impressions: number
  clicks: number
  ctr: number
  predicted_ctr?: number
  is_winner: boolean
}

export interface StatisticalSignificance {
  is_significant: boolean
  p_value?: number
  confidence_level: number
  winner_id?: number
  winner_name?: string
  relative_improvement?: number
  message: string
}
