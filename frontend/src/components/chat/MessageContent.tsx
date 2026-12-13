interface MessageContentProps {
  content: string;
  role: string;
}

type Block =
  | { type: "paragraph"; text: string }
  | { type: "heading"; level: 1 | 2 | 3; text: string }
  | { type: "list"; ordered: boolean; items: string[] };

function parseBlocks(content: string): Block[] {
  const lines = content.replace(/\r\n/g, "\n").split("\n");
  const blocks: Block[] = [];
  let paragraph: string[] = [];
  let list: { ordered: boolean; items: string[] } | null = null;

  function flushParagraph() {
    if (paragraph.length === 0) return;
    blocks.push({ type: "paragraph", text: paragraph.join("\n") });
    paragraph = [];
  }

  function flushList() {
    if (!list) return;
    blocks.push({ type: "list", ordered: list.ordered, items: list.items });
    list = null;
  }

  for (const line of lines) {
    const heading = /^(#{1,3})\s+(.*)$/.exec(line);
    const unordered = /^[-*]\s+(.*)$/.exec(line);
    const ordered = /^\d+[.)]\s+(.*)$/.exec(line);

    if (heading) {
      flushParagraph();
      flushList();
      const level = heading[1].length as 1 | 2 | 3;
      blocks.push({ type: "heading", level, text: heading[2] });
      continue;
    }

    if (unordered || ordered) {
      flushParagraph();
      const item = (unordered ?? ordered)?.[1] ?? "";
      const orderedList = Boolean(ordered);

      if (!list || list.ordered !== orderedList) {
        flushList();
        list = { ordered: orderedList, items: [item] };
      } else {
        list.items.push(item);
      }
      continue;
    }

    if (line.trim() === "") {
      flushParagraph();
      flushList();
      continue;
    }

    flushList();
    paragraph.push(line);
  }

  flushParagraph();
  flushList();

  return blocks;
}

export function MessageContent({ content, role }: MessageContentProps) {
  if (role === "user") {
    return <p className="whitespace-pre-wrap">{content}</p>;
  }

  const blocks = parseBlocks(content);

  if (blocks.length === 1 && blocks[0]?.type === "paragraph") {
    return <p className="whitespace-pre-wrap">{blocks[0].text}</p>;
  }

  return (
    <div className="space-y-2">
      {blocks.map((block, index) => {
        if (block.type === "heading") {
          const className =
            block.level === 1
              ? "text-base font-semibold text-ink"
              : "text-sm font-semibold text-ink";

          if (block.level === 1) {
            return (
              <h3 key={index} className={className}>
                {block.text}
              </h3>
            );
          }

          return (
            <h4 key={index} className={className}>
              {block.text}
            </h4>
          );
        }

        if (block.type === "list") {
          const ListTag = block.ordered ? "ol" : "ul";

          return (
            <ListTag
              key={index}
              className={`space-y-1 pl-5 ${
                block.ordered ? "list-decimal" : "list-disc"
              }`}
            >
              {block.items.map((item, itemIndex) => (
                <li key={itemIndex}>{item}</li>
              ))}
            </ListTag>
          );
        }

        return (
          <p key={index} className="whitespace-pre-wrap">
            {block.text}
          </p>
        );
      })}
    </div>
  );
}
