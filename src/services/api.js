// services/api.js

const API_URL = 'http://127.0.0.1:5000';

export async function searchFood(query) {
    try {
        const response = await fetch(`${API_URL}/food-search?query=${encodeURIComponent(query)}`);
        const data = await response.json();

        if (!response.ok) {
            console.log("Food search error:", data.error);
            return [];
        }

        return data.foods;
    } catch (err) {
        console.log("Can't reach the backend:", err);
        return [];
    }
}