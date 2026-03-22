import { useState, useEffect, useRef } from 'react'

// ==================== ICONS ====================
const UploadIcon = () => (
  <svg className="w-12 h-12 text-gold-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
  </svg>
)

const CategoryIcon = ({ category }) => {
  const icons = {
    saree: '🧣', lehenga: '👗', kurti: '👚',
    salwar_suit: '👘', gown: '💃', dupatta: '🧕'
  }
  return <span className="text-2xl">{icons[category] || '👗'}</span>
}

// ==================== CLIENT-SIDE AI SEARCH ====================
function cosineSimilarity(vecA, vecB) {
  let dotProduct = 0;
  let normA = 0;
  let normB = 0;
  for (let i = 0; i < vecA.length; i++) {
      dotProduct += vecA[i] * vecB[i];
      normA += vecA[i] * vecA[i];
      normB += vecB[i] * vecB[i];
  }
  if (normA === 0 || normB === 0) return 0;
  return dotProduct / (Math.sqrt(normA) * Math.sqrt(normB));
}

// ==================== APP ====================
function App() {
  const [activeTab, setActiveTab] = useState('describe')
  const [query, setQuery] = useState('')
  const [image, setImage] = useState(null)
  const [imagePreview, setImagePreview] = useState(null)
  const [category, setCategory] = useState('All')
  const [occasion, setOccasion] = useState('All')
  const [maxPrice, setMaxPrice] = useState(50000)
  const [categories, setCategories] = useState(['All'])
  const [occasions, setOccasions] = useState(['All'])
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [hasSearched, setHasSearched] = useState(false)
  const [catalog, setCatalog] = useState([])
  const [catalogLoaded, setCatalogLoaded] = useState(false)
  const resultsRef = useRef(null)
  const fileInputRef = useRef(null)

  const worker = useRef(null)
  const [modelReady, setModelReady] = useState(false)
  const [modelProgress, setModelProgress] = useState('')

  // Load catalog on mount (from static JSON, no backend needed!)
  useEffect(() => {
    fetch('/catalog.json')
      .then(res => res.json())
      .then(data => {
        setCatalog(data)
        setCatalogLoaded(true)

        // Extract unique categories and occasions
        const cats = [...new Set(data.map(i => i.category))].sort()
        const occs = [...new Set(data.map(i => i.occasion))].sort()
        setCategories(['All', ...cats])
        setOccasions(['All', ...occs])
      })
      .catch(err => console.error('Failed to load catalog:', err))

    // Initialize Transformers.js Web Worker
    worker.current = new Worker(new URL('./worker.js', import.meta.url), { type: 'module' })
    worker.current.addEventListener('message', (e) => {
      if (e.data.status === 'ready') {
        setModelReady(true)
        setModelProgress('')
      } else if (e.data.status === 'progress') {
        setModelProgress(`Loading AI: ${Math.round(e.data.progress || 0)}%`)
      }
    })
    
    // Start model loading
    worker.current.postMessage({ type: 'init' })

    return () => worker.current?.terminate()
  }, [])

  const handleImageChange = (e) => {
    const file = e.target.files[0]
    if (file) {
      setImage(file)
      const reader = new FileReader()
      reader.onloadend = () => setImagePreview(reader.result)
      reader.readAsDataURL(file)
    }
  }

  const handleSearch = () => {
    if (!query && !image) return
    if (!modelReady) {
      alert("Please wait for the AI model to finish loading.")
      return
    }

    setLoading(true)
    setHasSearched(true)

    const processResults = (scored) => {
      let filtered = scored
      // Apply filters
      if (category && category !== 'All') {
        filtered = filtered.filter(i => i.category.toLowerCase() === category.toLowerCase())
      }
      if (occasion && occasion !== 'All') {
        filtered = filtered.filter(i => i.occasion.toLowerCase() === occasion.toLowerCase())
      }
      if (maxPrice) {
        filtered = filtered.filter(i => i.price_inr <= maxPrice)
      }

      // Sort by semantic cosine score, take top 12
      filtered.sort((a, b) => b.score - a.score)
      const top = filtered.slice(0, 12)

      const mappedResults = top.map(item => {
        let percent = Math.max(45, Math.round(item.score * 100))
        if (item.score === 0) percent = 45 
        if (item.score > 0.75) percent = Math.min(99, Math.round(item.score * 115))
        return { ...item, match_percent: percent }
      })

      setResults({
        results: mappedResults,
        count: mappedResults.length,
        query: query || 'visual search'
      })
      setLoading(false)
      setTimeout(() => resultsRef.current?.scrollIntoView({ behavior: 'smooth' }), 100)
    }

    if (query && worker.current) {
      const handleWorkerMessage = (e) => {
        if (e.data.status === 'complete') {
          worker.current.removeEventListener('message', handleWorkerMessage)
          const queryEmbedding = e.data.embedding
          
          let scored = catalog.map(item => {
            let score = 0
            if (item.embedding && item.embedding.length > 0) {
              score = cosineSimilarity(queryEmbedding, item.embedding)
            }
            return { ...item, score }
          })
          processResults(scored)
        }
      }
      worker.current.addEventListener('message', handleWorkerMessage)
      worker.current.postMessage({ type: 'extract', text: query })
    } else {
      let scored = catalog.map(item => ({ ...item, score: 0 }))
      processResults(scored)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && query && !loading && modelReady) handleSearch()
  }

  return (
    <div className="min-h-screen mesh-bg">
      {/* Hero Section */}
      <section className="relative min-h-screen flex flex-col items-center justify-center px-4 py-20">
        {/* Floating particles */}
        <div className="absolute inset-0 overflow-hidden pointer-events-none">
          {[...Array(20)].map((_, i) => (
            <div
              key={i}
              className="particle"
              style={{
                left: `${Math.random() * 100}%`,
                animationDelay: `${Math.random() * 8}s`,
                animationDuration: `${8 + Math.random() * 4}s`
              }}
            />
          ))}
        </div>

        <div className="relative z-10 max-w-4xl w-full">
          {/* Header */}
          <div className="text-center mb-12 animate-fade-in">
            <h1 className="font-display text-5xl md:text-7xl font-bold mb-4 bg-gradient-to-r from-gold-400 via-gold-500 to-gold-400 bg-clip-text text-transparent">
              Find Your Perfect Style
            </h1>
            <p className="text-gray-400 text-lg md:text-xl">
              Describe it. Show it. Discover it. — AI-Powered Fashion Search
            </p>
            {catalogLoaded && (
              <p className="text-gold-400/60 text-sm mt-2">
                ✨ {catalog.length} curated styles loaded {modelProgress ? `| ${modelProgress}` : (modelReady ? '| 🧠 AI Ready' : '')}
              </p>
            )}
          </div>

          {/* Search Box */}
          <div className="bg-dark-800/80 backdrop-blur-xl rounded-2xl border border-dark-700 p-6 md:p-8 animate-slide-up">
            {/* Tabs */}
            <div className="flex gap-2 mb-6">
              <button
                onClick={() => setActiveTab('describe')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-all ${
                  activeTab === 'describe'
                    ? 'bg-gold-400 text-dark-900 font-medium'
                    : 'text-gray-400 hover:text-white hover:bg-dark-700'
                }`}
              >
                ✍️ Describe
              </button>
              <button
                onClick={() => setActiveTab('upload')}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-all ${
                  activeTab === 'upload'
                    ? 'bg-gold-400 text-dark-900 font-medium'
                    : 'text-gray-400 hover:text-white hover:bg-dark-700'
                }`}
              >
                📸 Upload Photo
              </button>
            </div>

            {/* Input Area */}
            <div className="mb-6">
              {activeTab === 'describe' ? (
                <textarea
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="e.g. red silk lehenga for wedding, casual kurti under 2000, elegant gown..."
                  className="w-full h-32 bg-dark-900 border border-dark-700 rounded-xl p-4 text-white placeholder-gray-500 focus:border-gold-400 focus:outline-none transition-colors resize-none"
                />
              ) : (
                <div
                  onClick={() => fileInputRef.current?.click()}
                  className={`w-full h-32 border-2 border-dashed rounded-xl flex flex-col items-center justify-center cursor-pointer transition-all ${
                    imagePreview ? 'border-gold-400' : 'border-dark-700 hover:border-gold-400'
                  }`}
                >
                  {imagePreview ? (
                    <div className="relative">
                      <img src={imagePreview} alt="Preview" className="h-28 rounded-lg object-cover" />
                      <button
                        onClick={(e) => { e.stopPropagation(); setImage(null); setImagePreview(null) }}
                        className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm"
                      >×</button>
                    </div>
                  ) : (
                    <>
                      <UploadIcon />
                      <p className="text-gray-400 mt-2">Drag and drop or click to upload</p>
                    </>
                  )}
                  <input ref={fileInputRef} type="file" accept="image/*" onChange={handleImageChange} className="hidden" />
                </div>
              )}
            </div>

            {/* Filters */}
            <div className="flex flex-wrap gap-4 mb-6">
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="bg-dark-900 border border-dark-700 rounded-lg px-4 py-2 text-white focus:border-gold-400 focus:outline-none"
              >
                {categories.map(c => (
                  <option key={c} value={c}>{c === 'All' ? 'All Categories' : c.charAt(0).toUpperCase() + c.slice(1).replace('_', ' ')}</option>
                ))}
              </select>

              <select
                value={occasion}
                onChange={(e) => setOccasion(e.target.value)}
                className="bg-dark-900 border border-dark-700 rounded-lg px-4 py-2 text-white focus:border-gold-400 focus:outline-none"
              >
                {occasions.map(o => (
                  <option key={o} value={o}>{o === 'All' ? 'All Occasions' : o.charAt(0).toUpperCase() + o.slice(1)}</option>
                ))}
              </select>

              <div className="flex items-center gap-2">
                <span className="text-gray-400 text-sm">Budget:</span>
                <input
                  type="range" min="500" max="50000" step="500"
                  value={maxPrice}
                  onChange={(e) => setMaxPrice(Number(e.target.value))}
                  className="w-32 accent-gold-400"
                />
                <span className="text-gold-400 font-medium">₹{maxPrice.toLocaleString()}</span>
              </div>
            </div>

            {/* Search Button */}
            <button
              id="discover-styles-btn"
              onClick={handleSearch}
              disabled={loading || (!query && !image)}
              className={`w-full py-4 rounded-xl font-semibold text-lg transition-all gold-glow ${
                loading || (!query && !image)
                  ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
                  : 'bg-gold-400 text-dark-900 hover:bg-gold-500 active:scale-[0.98]'
              }`}
            >
              {loading ? (
                <span className="flex items-center justify-center gap-2">
                  <span className="w-5 h-5 border-2 border-dark-900 border-t-transparent rounded-full animate-spin" />
                  Searching...
                </span>
              ) : 'Discover Styles →'}
            </button>
          </div>
        </div>
      </section>

      {/* Results Section */}
      {hasSearched && (
        <section ref={resultsRef} className="px-4 py-16 max-w-7xl mx-auto">
          {loading ? (
            <div className="flex flex-col items-center justify-center py-20">
              <div className="w-20 h-20 rounded-full border-4 border-gold-400 border-t-transparent animate-spin mb-6" />
              <p className="text-gold-400 text-xl animate-pulse">AI is analyzing your style...</p>
            </div>
          ) : results?.results?.length === 0 ? (
            <div className="text-center py-20">
              <p className="text-gray-400 text-xl">No exact matches found.</p>
              <p className="text-gray-500 mt-2">Try describing differently or adjust your filters.</p>
            </div>
          ) : (
            <div>
              {/* Results Header */}
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-2xl font-bold text-white">
                    Found {results?.count} matches
                  </h2>
                  <p className="text-gray-400">"{results?.query}"</p>
                </div>
                <button
                  onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
                  className="text-gold-400 hover:text-gold-500 transition-colors"
                >
                  ← Search Again
                </button>
              </div>

              {/* Results Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {results?.results?.map((item, index) => (
                  <div
                    key={item.id}
                    className="bg-dark-800 rounded-xl border border-dark-700 overflow-hidden card-hover animate-slide-up"
                    style={{ animationDelay: `${index * 0.1}s` }}
                  >
                    {/* Product Image */}
                    <div className="h-64 bg-dark-900 relative group">
                      {item.image_url ? (
                        <img
                          src={item.image_url}
                          alt={item.name}
                          className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                          loading="lazy"
                        />
                      ) : (
                        <div className="w-full h-full bg-gradient-to-br from-dark-700 to-dark-900 flex items-center justify-center">
                          <CategoryIcon category={item.category} />
                        </div>
                      )}
                      <div className="absolute top-3 right-3 flex gap-2">
                        <span className="px-2 py-1 text-xs border border-gold-400/50 bg-black/40 backdrop-blur-md rounded-full text-gold-400">
                          {item.category}
                        </span>
                      </div>
                    </div>

                    {/* Content */}
                    <div className="p-4">
                      <div className="flex gap-2 mb-2">
                        <span className="px-2 py-1 text-xs bg-orange-500/20 text-orange-400 rounded-full">
                          {item.occasion}
                        </span>
                        <span className="px-2 py-1 text-xs bg-blue-500/20 text-blue-400 rounded-full">
                          {item.color}
                        </span>
                      </div>

                      <h3 className="font-semibold text-white mb-2">{item.name}</h3>

                      {/* Match Score */}
                      <div className="mb-3">
                        <div className="h-2 bg-dark-700 rounded-full overflow-hidden">
                          <div
                            className="h-full bg-gradient-to-r from-gold-400 to-gold-500 progress-animate"
                            style={{ width: `${item.match_percent}%` }}
                          />
                        </div>
                        <p className="text-gold-400 text-sm mt-1">{item.match_percent}% match</p>
                      </div>

                      <p className="text-gold-400 text-2xl font-bold mb-2">
                        ₹{item.price_inr.toLocaleString()}
                      </p>

                      <p className="text-gray-400 text-sm mb-3 line-clamp-2">
                        {item.description}
                      </p>

                      <div className="text-gray-500 text-sm mb-4">
                        <span>{item.fabric}</span> • <span>{item.color}</span>
                      </div>

                      <a
                        href={item.myntra_search_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="block w-full py-2 bg-gold-400 text-dark-900 text-center rounded-lg font-medium hover:bg-gold-500 transition-colors"
                      >
                        Shop on Myntra →
                      </a>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}

      {/* Footer */}
      <footer className="border-t border-dark-700 py-8 text-center">
        <p className="text-gray-500 text-sm">
          StyleFind — AI-Powered Fashion Discovery with {catalog.length} Curated Styles
        </p>
        <p className="text-gray-600 text-xs mt-2">
          Results are curated suggestions. Prices may vary on Myntra.
        </p>
      </footer>
    </div>
  )
}

export default App
