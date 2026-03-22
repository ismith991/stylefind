import { pipeline, env } from '@xenova/transformers';

// Use browser cache and prevent local model fetching
env.allowLocalModels = false;
env.useBrowserCache = true;

class TextEmbeddingPipeline {
    static task = 'feature-extraction';
    static model = 'Xenova/all-MiniLM-L6-v2';
    static instance = null;

    static async getInstance(progress_callback = null) {
        if (this.instance === null) {
            this.instance = pipeline(this.task, this.model, { progress_callback });
        }
        return this.instance;
    }
}

self.addEventListener('message', async (event) => {
    try {
        const { text, type } = event.data;
        
        if (type === 'init') {
            // Pre-load the model
            await TextEmbeddingPipeline.getInstance(progress => {
                self.postMessage({ status: 'progress', ...progress });
            });
            self.postMessage({ status: 'ready' });
            return;
        }

        if (type === 'extract') {
            const extractor = await TextEmbeddingPipeline.getInstance();
            const output = await extractor(text, { pooling: 'mean', normalize: true });
            self.postMessage({ status: 'complete', embedding: Array.from(output.data) });
        }
    } catch (error) {
        self.postMessage({ status: 'error', error: error.message });
    }
});
