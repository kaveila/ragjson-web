import { useState } from "react";
import type { Chunk } from "../types";

export function ChunkList({ chunks }: { chunks: Chunk[] }) {
  const [openIndex, setOpenIndex] = useState<number | null>(null);

  return (
    <div>
      <h2 style={{ fontSize: 16, marginBottom: 12 }}>
        Chunks ({chunks.length})
      </h2>
      {chunks.map((chunk) => (
        <div key={chunk.index} className="accordion-item">
          <button
            className="accordion-header"
            onClick={() =>
              setOpenIndex(openIndex === chunk.index ? null : chunk.index)
            }
          >
            <span>
              #{chunk.index} — {chunk.content.slice(0, 60)}
              {chunk.content.length > 60 ? "…" : ""}
            </span>
            <span>
              {chunk.embedded ? "✅" : "⬜"} {chunk.content.length} chars
            </span>
          </button>
          {openIndex === chunk.index && (
            <div className="accordion-body">{chunk.content}</div>
          )}
        </div>
      ))}
    </div>
  );
}
