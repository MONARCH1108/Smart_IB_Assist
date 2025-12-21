import { useState, useEffect } from 'react'

export default function Message({ role, text }) {
  const [formattedContent, setFormattedContent] = useState(null)

  useEffect(() => {
    setFormattedContent(parseAndFormatText(text))
  }, [text])

  const parseAndFormatText = (content) => {
    if (!content) return content

    // Split content into lines for processing
    const lines = content.split('\n')
    const elements = []
    let inTable = false
    let tableRows = []
    let inCodeBlock = false
    let codeContent = []
    let listItems = []
    let inList = false

    lines.forEach((line, index) => {
      // Handle code blocks (```)
      if (line.trim().startsWith('```')) {
        if (inCodeBlock) {
          // End code block
          elements.push(
            <div key={`code-${index}`} className="code-block">
              <pre><code>{codeContent.join('\n')}</code></pre>
            </div>
          )
          codeContent = []
          inCodeBlock = false
        } else {
          // Start code block
          inCodeBlock = true
        }
        return
      }

      if (inCodeBlock) {
        codeContent.push(line)
        return
      }

      // Handle tables (| separated)
      if (line.includes('|') && line.split('|').length > 2) {
        const cells = line.split('|').map(cell => cell.trim()).filter(cell => cell !== '')
        if (!inTable) {
          inTable = true
          tableRows = []
        }
        tableRows.push(cells)
        return
      } else if (inTable) {
        // End table
        elements.push(
          <div key={`table-${index}`} className="data-table-container">
            <table className="data-table">
              <tbody>
                {tableRows.map((row, rowIndex) => (
                  <tr key={rowIndex} className={rowIndex === 0 ? 'header-row' : ''}>
                    {row.map((cell, cellIndex) => (
                      <td key={cellIndex}>{cell}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )
        inTable = false
        tableRows = []
      }

      // Handle lists
      if (line.trim().match(/^[-*•]\s/) || line.trim().match(/^\d+\.\s/)) {
        if (!inList) {
          inList = true
          listItems = []
        }
        listItems.push(line.trim())
        return
      } else if (inList) {
        // End list
        const isOrdered = listItems[0]?.match(/^\d+\.\s/)
        const ListTag = isOrdered ? 'ol' : 'ul'

        elements.push(
          <ListTag key={`list-${index}`} className="formatted-list">
            {listItems.map((item, itemIndex) => {
              const cleanItem = item.replace(/^[-*•]\s/, '').replace(/^\d+\.\s/, '')
              return <li key={itemIndex}>{parseInlineFormatting(cleanItem)}</li>
            })}
          </ListTag>
        )
        inList = false
        listItems = []
      }

      // Handle headers
      if (line.trim().match(/^#{1,6}\s/)) {
        const level = line.trim().match(/^#{1,6}/)[0].length
        const headerText = line.replace(/^#{1,6}\s/, '')
        const HeaderTag = `h${Math.min(level + 2, 6)}` // h3, h4, h5, h6
        elements.push(
          <HeaderTag key={index} className="message-header">
            {parseInlineFormatting(headerText)}
          </HeaderTag>
        )
        return
      }

      // Handle empty lines
      if (line.trim() === '') {
        elements.push(<br key={index} />)
        return
      }

      // Regular paragraphs with inline formatting
      elements.push(
        <p key={index} className="message-paragraph">
          {parseInlineFormatting(line)}
        </p>
      )
    })

    // Handle any remaining content
    if (inTable && tableRows.length > 0) {
      elements.push(
        <div key="final-table" className="data-table-container">
          <table className="data-table">
            <tbody>
              {tableRows.map((row, rowIndex) => (
                <tr key={rowIndex} className={rowIndex === 0 ? 'header-row' : ''}>
                  {row.map((cell, cellIndex) => (
                    <td key={cellIndex}>{cell}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )
    }

    if (inList && listItems.length > 0) {
      const isOrdered = listItems[0]?.match(/^\d+\.\s/)
      const ListTag = isOrdered ? 'ol' : 'ul'

      elements.push(
        <ListTag key="final-list" className="formatted-list">
          {listItems.map((item, itemIndex) => {
            const cleanItem = item.replace(/^[-*•]\s/, '').replace(/^\d+\.\s/, '')
            return <li key={itemIndex}>{parseInlineFormatting(cleanItem)}</li>
          })}
        </ListTag>
      )
    }

    return elements
  }

  const parseInlineFormatting = (text) => {
    if (!text) return text

    // Handle bold (**text** or *text*)
    text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    text = text.replace(/\*(.*?)\*/g, '<em>$1</em>')

    // Handle inline code (`code`)
    text = text.replace(/`([^`]+)`/g, '<code>$1</code>')

    // Handle links [text](url)
    text = text.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>')

    // Handle numbers with commas (financial formatting)
    text = text.replace(/\$?(\d{1,3}(?:,\d{3})*(?:\.\d+)?)/g, (match) => {
      if (match.includes('$')) return match
      const num = parseFloat(match.replace(/,/g, ''))
      if (!isNaN(num) && num > 999) {
        return num.toLocaleString()
      }
      return match
    })

    // Split by HTML tags and create React elements
    const parts = text.split(/(<[^>]+>)/g)
    return parts.map((part, index) => {
      if (part.startsWith('<') && part.endsWith('>')) {
        const tagMatch = part.match(/^<(\w+)/)
        if (!tagMatch) return part

        const tag = tagMatch[1]
        const content = part.replace(/^<\w+>/, '').replace(/<\/\w+>$/, '')

        switch (tag) {
          case 'strong':
            return <strong key={index}>{content}</strong>
          case 'em':
            return <em key={index}>{content}</em>
          case 'code':
            return <code key={index} className="inline-code">{content}</code>
          case 'a':
            const hrefMatch = part.match(/href="([^"]+)"/)
            const href = hrefMatch ? hrefMatch[1] : '#'
            return <a key={index} href={href} target="_blank" rel="noopener noreferrer" className="message-link">{content}</a>
          default:
            return part
        }
      }
      return part
    })
  }

  return (
    <div className={`message ${role}`}>
      <div className="message-content">
        {formattedContent || <pre>{text}</pre>}
      </div>
    </div>
  )
}
