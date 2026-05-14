import { useState } from "react";
import { Card } from "../components/ui/Card";
import { Input } from "../components/ui/Input";
import { Search, Award, ChevronDown, CheckCircle, XCircle } from "lucide-react";
import { motion } from "motion/react";

export function Schemes() {
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedFilter, setSelectedFilter] = useState("All");
  const [expandedScheme, setExpandedScheme] = useState<number | null>(null);

  const filters = ["All", "Eligible", "Not Eligible", "Subsidies", "Insurance"];

  const schemes = [
    {
      id: 1,
      name: "PM-KISAN Scheme",
      description: "Direct income support to farmers",
      amount: "₹6,000 per year",
      eligible: true,
      category: "Income Support",
      details:
        "Under this scheme, income support of ₹6,000 per year is provided to all farmer families across the country in three equal installments of ₹2,000 each.",
      requirements: [
        "Must be a farmer",
        "Must have cultivable land",
        "Aadhaar card required",
      ],
    },
    {
      id: 2,
      name: "Pradhan Mantri Fasal Bima Yojana",
      description: "Crop insurance scheme",
      amount: "Up to ₹2 lakh",
      eligible: true,
      category: "Insurance",
      details:
        "Provides insurance coverage and financial support to farmers in the event of crop failure due to natural calamities, pests, and diseases.",
      requirements: [
        "Must be a farmer",
        "Land ownership documents",
        "Premium payment required",
      ],
    },
    {
      id: 3,
      name: "Kisan Credit Card",
      description: "Credit facility for farmers",
      amount: "Up to ₹3 lakh",
      eligible: false,
      category: "Credit",
      details:
        "Provides adequate and timely credit support to farmers for their cultivation and other needs including post-harvest expenses.",
      requirements: [
        "Must be a farmer",
        "Land ownership proof",
        "Bank account",
        "Credit history verification",
      ],
    },
    {
      id: 4,
      name: "Soil Health Card Scheme",
      description: "Free soil testing and health cards",
      amount: "Free",
      eligible: true,
      category: "Subsidies",
      details:
        "Provides soil health cards to farmers which carry crop-wise recommendations of nutrients and fertilizers required for individual farms.",
      requirements: ["Must be a farmer", "Land ownership documents"],
    },
    {
      id: 5,
      name: "Paramparagat Krishi Vikas Yojana",
      description: "Organic farming support",
      amount: "₹50,000 per hectare",
      eligible: true,
      category: "Subsidies",
      details:
        "An elaborated component of Soil Health Management (SHM) scheme for promoting organic farming in the country.",
      requirements: [
        "Must practice organic farming",
        "Form farmer groups",
        "Training participation",
      ],
    },
  ];

  const filteredSchemes = schemes.filter((scheme) => {
    const matchesSearch =
      scheme.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      scheme.description.toLowerCase().includes(searchQuery.toLowerCase());

    const matchesFilter =
      selectedFilter === "All" ||
      (selectedFilter === "Eligible" && scheme.eligible) ||
      (selectedFilter === "Not Eligible" && !scheme.eligible) ||
      scheme.category === selectedFilter;

    return matchesSearch && matchesFilter;
  });

  return (
    <div className="min-h-screen bg-background pb-24">
      {/* Header */}
      <div className="bg-gradient-to-br from-secondary to-primary p-6 rounded-b-3xl shadow-xl">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h1 className="text-white text-3xl font-bold mb-2">
            Government Schemes
          </h1>
          <p className="text-white/80">Explore schemes for farmers</p>
        </motion.div>
      </div>

      <div className="p-6 space-y-6">
        {/* Search */}
        <Input
          type="text"
          placeholder="Search schemes..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          icon={<Search className="h-5 w-5" />}
        />

        {/* Filters */}
        <div className="flex gap-2 overflow-x-auto pb-2">
          {filters.map((filter) => (
            <button
              key={filter}
              onClick={() => setSelectedFilter(filter)}
              className={`px-4 py-2 rounded-full text-sm font-medium whitespace-nowrap transition-all ${
                selectedFilter === filter
                  ? "bg-primary text-white shadow-md"
                  : "bg-white text-foreground border border-border hover:border-primary"
              }`}
            >
              {filter}
            </button>
          ))}
        </div>

        {/* Schemes List */}
        <div className="space-y-4">
          {filteredSchemes.map((scheme, index) => (
            <motion.div
              key={scheme.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.05 }}
            >
              <Card className="overflow-hidden">
                <div className="p-4">
                  <div className="flex items-start gap-4 mb-3">
                    <div className="bg-secondary/10 p-3 rounded-2xl flex-shrink-0">
                      <Award className="h-6 w-6 text-secondary" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <h4 className="font-bold mb-1">{scheme.name}</h4>
                      <p className="text-sm text-muted-foreground mb-2">
                        {scheme.description}
                      </p>
                      <div className="flex items-center gap-2 flex-wrap">
                        <span className="inline-block px-3 py-1 bg-primary/10 text-primary text-xs rounded-full font-medium">
                          {scheme.amount}
                        </span>
                        <span
                          className={`inline-flex items-center gap-1 px-3 py-1 text-xs rounded-full font-medium ${
                            scheme.eligible
                              ? "bg-green-100 text-green-700"
                              : "bg-red-100 text-red-700"
                          }`}
                        >
                          {scheme.eligible ? (
                            <CheckCircle className="h-3 w-3" />
                          ) : (
                            <XCircle className="h-3 w-3" />
                          )}
                          {scheme.eligible ? "Eligible" : "Not Eligible"}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Expandable Details */}
                  <button
                    onClick={() =>
                      setExpandedScheme(
                        expandedScheme === scheme.id ? null : scheme.id
                      )
                    }
                    className="flex items-center gap-2 text-sm text-primary hover:underline"
                  >
                    {expandedScheme === scheme.id ? "Hide" : "Show"} Details
                    <ChevronDown
                      className={`h-4 w-4 transition-transform ${
                        expandedScheme === scheme.id ? "rotate-180" : ""
                      }`}
                    />
                  </button>
                </div>

                {expandedScheme === scheme.id && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    exit={{ height: 0, opacity: 0 }}
                    className="border-t border-border px-4 py-4 bg-muted/30"
                  >
                    <p className="text-sm text-foreground mb-3">
                      {scheme.details}
                    </p>
                    <h5 className="font-bold text-sm mb-2">Requirements:</h5>
                    <ul className="list-disc list-inside text-sm text-muted-foreground space-y-1">
                      {scheme.requirements.map((req, i) => (
                        <li key={i}>{req}</li>
                      ))}
                    </ul>
                  </motion.div>
                )}
              </Card>
            </motion.div>
          ))}
        </div>

        {filteredSchemes.length === 0 && (
          <div className="text-center py-12">
            <Award className="h-16 w-16 text-muted-foreground/30 mx-auto mb-4" />
            <p className="text-muted-foreground">No schemes found</p>
          </div>
        )}
      </div>
    </div>
  );
}
