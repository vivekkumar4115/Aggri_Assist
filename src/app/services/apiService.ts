const API_BASE_URL = "http://localhost:8001";

export interface DiseasePrediction {
  disease: str;
  confidence: number;
  crop: str;
}

export interface RagResponse {
  suggestion: string;
  precautions: string[];
  treatment: string[];
  confidence: number;
  sources: string[];
}

export const apiService = {
  async detectDisease(imageBlob: Blob, crop: string = "Rice"): Promise<DiseasePrediction> {
    const formData = new FormData();
    formData.append("image", imageBlob, "image.jpg");
    formData.append("crop", crop);

    const response = await fetch(`${API_BASE_URL}/detect-disease`, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      throw new Error("Failed to detect disease");
    }

    return response.json();
  },

  async getRagSuggestion(
    crop: string,
    disease: string,
    location: string = "India",
    farmerLevel: string = "beginner"
  ): Promise<RagResponse> {
    const response = await fetch(`${API_BASE_URL}/rag-suggestion`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        crop,
        disease,
        location,
        farmer_level: farmerLevel,
      }),
    });

    if (!response.ok) {
      throw new Error("Failed to get RAG suggestion");
    }

    return response.json();
  },

  async checkHealth() {
    const response = await fetch(`${API_BASE_URL}/health`);
    return response.json();
  },

  async getWeather(lat?: number, lon?: number, q?: string) {
    let url = `${API_BASE_URL}/weather`;
    const params = new URLSearchParams();
    if (lat) params.append("lat", lat.toString());
    if (lon) params.append("lon", lon.toString());
    if (q) params.append("q", q);
    
    if (params.toString()) {
      url += `?${params.toString()}`;
    }

    const response = await fetch(url);
    if (!response.ok) throw new Error("Weather fetch failed");
    return response.json();
  },
};
