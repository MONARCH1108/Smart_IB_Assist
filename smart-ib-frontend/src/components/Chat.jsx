import { useState, useRef, useEffect } from 'react'
import { sendChat } from '../api/api'
import Message from './Message'
import Loading from './Loading'

export default function Chat() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(scrollToBottom, [messages])

  const handleSend = async () => {
    if (!input.trim() || loading) return

    const userMessage = { role: "user", text: input }
    setMessages(prev => [...prev, userMessage])
    setInput("")
    setLoading(true)

    try {
      const res = await sendChat(input)
      setMessages(prev => [
        ...prev,
        { role: "assistant", text: res.answer }
      ])
    } catch (error) {
      setMessages(prev => [
        ...prev,
        { role: "assistant", text: "Error: Unable to get response. Please check your connection and try again." }
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="chat">
      <div className="messages">
        {messages.length === 0 && !loading && (
          <div className="welcome-message">
            <h3>Investment Banking Assistant</h3>
            <p>Professional analysis and insights for investment banking professionals.</p>
            <p>Examples: "Analyze Apple's financial performance" or "Compare valuation metrics for Microsoft and Google"</p>
          </div>
        )}
        {messages.map((m, i) => (
          <Message key={i} role={m.role} text={m.text} />
        ))}
        {loading && (
          <div className="message assistant">
            <Loading message="Analyzing your query..." />
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="input-box">
        <textarea
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Enter your investment banking query... (Press Enter to send)"
          disabled={loading}
          rows="1"
          style={{ resize: 'none', overflow: 'hidden' }}
          onInput={(e) => {
            e.target.style.height = 'auto'
            e.target.style.height = e.target.scrollHeight + 'px'
          }}
        />
        <button onClick={handleSend} disabled={loading || !input.trim()}>
          {loading ? 'Processing' : 'Send'}
        </button>
      </div>
    </div>
  )
}
