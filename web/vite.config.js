import {defineConfig} from 'vite'

export default defineConfig({
  build: {
    license: { fileName: 'dependencies.txt' },
    // The Three.js renderer lives in a separate, deferred chunk.
    chunkSizeWarningLimit: 1100
  },
})
