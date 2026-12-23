import {useState} from 'react';
import Ai from '../Style/Ai.css'

// Your Flask backend. This URL is not a secret.
// Change it to your live backend URL when you deploy (or 5001 if you moved ports).
const API_URL = 'http://127.0.0.1:5000';

function AiChat(){

    const[ai , setAi] = useState(null);
    const[ask , setAsk] = useState('');

    const fetchAi = async() => {
        try {
            const response = await fetch(`${API_URL}/chat`, {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({ ask })
            });

            const data = await response.json();

            if (response.ok) {
                setAi(data.reply);
            } else {
                setAi(data.error || "Something went wrong, try again.");
            }
        } catch (err) {
            setAi("Can't reach the server. Is the backend running?");
        }
    };


    return (
        <div className={'ai'}>
            <div className={'ai-card'}>
                <div className={'ai-title'}>Ask the Fitness AI</div>

                <div className={'ai-row'}>
                    <input
                        className={'user-question'}
                        value={ask}
                        onChange={(e) => setAsk(e.target.value)}
                        placeholder="Ask me anything about fitness..."
                    />
                    <button onClick={fetchAi} className={'ai-btn'}>Ask</button>
                </div>

                {ai && <p className={'ai-answer'}>{ai}</p>}
            </div>
        </div>
    );

}

export default AiChat;