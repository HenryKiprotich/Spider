"use client";
import { useState } from "react";

interface SentimentData {
  username: string;
  text: string; // Now using textarea for this field
  sentiment: string;
  purchase_intent: string;
}

export default function SentimentForm() {
  const [formData, setFormData] = useState<SentimentData[]>([
    { username: "", text: "", sentiment: "", purchase_intent: "" },
  ]);

  const handleChange = (index: number, e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    const { name, value } = e.target;

    setFormData((prevFormData) =>
      prevFormData.map((item, i) =>
        i === index ? { ...item, [name]: value } : item
      )
    );
  };

  const addNewEntry = () => {
    setFormData([...formData, { username: "", text: "", sentiment: "", purchase_intent: "" }]);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    try {
        const response = await fetch("http://localhost:8000/api/collect/insert", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(formData),  // Make sure this is an array
        });

        if (!response.ok) throw new Error("Failed to submit data");

        alert("Data submitted successfully!");
    } catch (error) {
        console.error(error);
        alert("Error submitting data");
    }
};

  return (
    <div className="flex justify-center items-center min-h-screen bg-gray-100">
      <form onSubmit={handleSubmit} className="w-full max-w-lg space-y-4 p-6 bg-white">
        {formData.map((data, index) => (
          <div key={index} className="border-2 border-gray-400 p-4 rounded-md mb-4 bg-gray-50 shadow-md">
            
            <h3 className="font-semibold text-lg mb-2">Entry {index + 1}</h3>
            <label className="block mb-2">
              Username:
              <input
                type="text"
                name="username"
                value={data.username}
                onChange={(e) => handleChange(index, e)}
                className="block w-full border rounded-md p-2"
                required
              />
            </label>
  
            <label className="block mb-2">
              Comment:
              <textarea
                name="text"
                value={data.text}
                onChange={(e) => handleChange(index, e)}
                className="block w-full border rounded-md p-2"
                rows={3}
                required
              ></textarea>
            </label>
  
            <label className="block mb-2">
              Sentiment:
              <select
                name="sentiment"
                value={data.sentiment}
                onChange={(e) => handleChange(index, e)}
                className="block w-full border rounded-md p-2"
                required
              >
                <option value="">Select Sentiment</option>
                <option value="Positive">Positive</option>
                <option value="Negative">Negative</option>
              </select>
            </label>
  
            <label className="block mb-2">
              Purchase Intent:
              <select
                name="purchase_intent"
                value={data.purchase_intent}
                onChange={(e) => handleChange(index, e)}
                className="block w-full border rounded-md p-2"
                required
              >
                <option value="">Select Intent</option>
                <option value="Yes">Yes</option>
                <option value="No">No</option>
              </select>
            </label>
          </div>
        ))}
  
        <div className="flex justify-between">
          <button
            type="button"
            onClick={addNewEntry}
            className="bg-blue-500 text-white px-4 py-2 rounded-md"
          >
            Add More Entries
          </button>
  
          <button
            type="submit"
            className="bg-green-500 text-white px-4 py-2 rounded-md"
          >
            Submit
          </button>
        </div>
      </form>
    </div>
  );
} 