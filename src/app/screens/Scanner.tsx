import { useState, useRef } from "react";
import { Card } from "../components/ui/Card";
import { Button } from "../components/ui/Button";
import { apiService, DiseasePrediction } from "../services/apiService";
import {
  Camera,
  Upload,
  CheckCircle,
  AlertTriangle,
  Info,
  Loader2,
} from "lucide-react";
import { motion } from "motion/react";

export function Scanner() {
  const [scanned, setScanned] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<DiseasePrediction | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    setLoading(true);
    setPreviewUrl(URL.createObjectURL(file));

    try {
      const data = await apiService.detectDisease(file);
      setResult(data);
      setScanned(true);
    } catch (error) {
      console.error("Scanner error:", error);
      alert("Failed to analyze image. Please check if the backend is running.");
    } finally {
      setLoading(false);
    }
  };

  const triggerUpload = () => {
    fileInputRef.current?.click();
  };

  return (
    <div className="min-h-screen bg-background pb-24">
      {/* Header */}
      <div className="bg-gradient-to-br from-primary to-secondary p-6 rounded-b-3xl shadow-xl">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h1 className="text-white text-3xl font-bold mb-2">
            Crop Disease Scanner
          </h1>
          <p className="text-white/80">AI-powered disease detection</p>
        </motion.div>
      </div>

      <div className="p-6 space-y-6">
        <input
          type="file"
          ref={fileInputRef}
          onChange={handleFileChange}
          accept="image/*"
          className="hidden"
        />

        {!scanned ? (
          <>
            {/* Upload Area */}
            <Card className="p-8 text-center">
              <div className="w-32 h-32 mx-auto mb-6 bg-gradient-to-br from-primary/10 to-secondary/10 rounded-full flex items-center justify-center">
                {loading ? (
                  <Loader2 className="h-16 w-16 text-primary animate-spin" />
                ) : (
                  <Camera className="h-16 w-16 text-primary" />
                )}
              </div>
              <h3 className="text-xl font-bold mb-2">
                {loading ? "Analyzing..." : "Upload Crop Image"}
              </h3>
              <p className="text-muted-foreground mb-6">
                Take a clear photo of the affected crop for accurate analysis
              </p>
              <div className="flex flex-col gap-3">
                <Button 
                  onClick={triggerUpload} 
                  disabled={loading}
                  icon={<Camera className="h-5 w-5" />}
                >
                  {loading ? "Processing..." : "Take Photo / Upload"}
                </Button>
                <Button 
                  variant="outline" 
                  onClick={triggerUpload}
                  disabled={loading}
                  icon={<Upload className="h-5 w-5" />}
                >
                  Gallery
                </Button>
              </div>
            </Card>

            {/* Tips */}
            <Card className="p-4 bg-blue-50 border-blue-200">
              <div className="flex gap-3">
                <Info className="h-5 w-5 text-accent flex-shrink-0 mt-0.5" />
                <div>
                  <h4 className="font-bold mb-2">Tips for Best Results</h4>
                  <ul className="text-sm text-muted-foreground space-y-1 list-disc list-inside">
                    <li>Ensure good lighting conditions</li>
                    <li>Focus on affected areas of the crop</li>
                    <li>Keep the camera steady</li>
                    <li>Capture close-up details</li>
                  </ul>
                </div>
              </div>
            </Card>
          </>
        ) : (
          <>
            {/* Scan Results */}
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
            >
              <Card className="p-6">
                <div className="aspect-video bg-muted rounded-2xl mb-4 overflow-hidden flex items-center justify-center">
                  {previewUrl ? (
                    <img src={previewUrl} alt="Preview" className="w-full h-full object-cover" />
                  ) : (
                    <Camera className="h-16 w-16 text-primary/30" />
                  )}
                </div>
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h3 className="text-xl font-bold text-destructive">
                      {result?.disease || "Unknown Disease"}
                    </h3>
                    <p className="text-sm text-muted-foreground">
                      Detected with {((result?.confidence || 0) * 100).toFixed(1)}% confidence
                    </p>
                  </div>
                  <div
                    className={`px-4 py-2 rounded-full bg-orange-100 text-orange-700`}
                  >
                    <span className="font-medium">Analysis Complete</span>
                  </div>
                </div>

                {/* Info */}
                <div className="bg-blue-50 p-4 rounded-2xl border border-blue-200">
                  <div className="flex items-center gap-2 mb-2">
                    <Info className="h-5 w-5 text-accent" />
                    <span className="text-sm font-bold">Expert Tip</span>
                  </div>
                  <p className="text-sm text-muted-foreground">
                    Our AI models suggest that this could be <b>{result?.disease}</b> affecting your <b>{result?.crop}</b>. Use the Chat Assistant below for a detailed treatment plan!
                  </p>
                </div>
              </Card>
            </motion.div>

            {/* Actions */}
            <div className="flex gap-3">
              <Button className="flex-1" onClick={() => setScanned(false)}>
                Scan Again
              </Button>
              <Button 
                variant="outline" 
                className="flex-1"
                onClick={() => alert("Detailed report saved to your profile!")}
              >
                Save Report
              </Button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
