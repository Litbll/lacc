export type CsvParseResult = {
  headers: string[]
  rows: Array<Record<string, string>>
}

function splitCsvLine(line: string, delimiter: string): string[] {
  const out: string[] = []
  let current = ''
  let inQuotes = false

  for (let i = 0; i < line.length; i++) {
    const ch = line[i]
    if (ch === '"') {
      if (inQuotes && line[i + 1] === '"') {
        current += '"'
        i++
      } else {
        inQuotes = !inQuotes
      }
      continue
    }

    if (!inQuotes && ch === delimiter) {
      out.push(current)
      current = ''
      continue
    }

    current += ch
  }

  out.push(current)
  return out.map((s) => s.trim())
}

export function parseCsv(text: string, delimiter = ','): CsvParseResult {
  const normalized = text.replace(/\uFEFF/g, '').replace(/\r\n/g, '\n').replace(/\r/g, '\n')
  const lines = normalized
    .split('\n')
    .map((l) => l.trim())
    .filter((l) => l.length > 0)

  if (lines.length === 0) return { headers: [], rows: [] }

  const headerLine = lines[0] ?? ''
  if (!headerLine) return { headers: [], rows: [] }
  const headers = splitCsvLine(headerLine, delimiter).map((h) => h.trim())
  const rows = lines.slice(1).map((line) => {
    const cells = splitCsvLine(line, delimiter)
    const record: Record<string, string> = {}
    for (let i = 0; i < headers.length; i++) {
      const header = headers[i]
      if (!header) continue
      record[header] = cells[i] ?? ''
    }
    return record
  })

  return { headers, rows }
}

function csvEscape(value: unknown, delimiter: string): string {
  const str = value == null ? '' : String(value)
  const needsQuote = str.includes('"') || str.includes('\n') || str.includes('\r') || str.includes(delimiter)
  const escaped = str.replace(/"/g, '""')
  return needsQuote ? `"${escaped}"` : escaped
}

export function toCsv(headers: string[], rows: Array<Record<string, unknown>>, delimiter = ','): string {
  const headerLine = headers.map((h) => csvEscape(h, delimiter)).join(delimiter)
  const lines = rows.map((row) => headers.map((h) => csvEscape(row[h], delimiter)).join(delimiter))
  return [headerLine, ...lines].join('\n')
}
