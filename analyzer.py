"""
analyzer.py — Sends video content to Claude API for structured analysis.
Tailored for self-improvement / mental health / mindset content.
"""

import re
import anthropic


def build_video_context(video: dict) -> str:
    """Build a clean text block for one video."""
    parts = []
    title = video.get("title") or video.get("url", "Unknown")
    parts.append(f"[VIDEO: {title}]")
    parts.append(f"URL: {video.get('url', '')}")
    parts.append(f"Platform: {video.get('platform', 'unknown').upper()}")

    transcript = (video.get("transcript") or "").strip()
    caption = (video.get("caption") or "").strip()
    manual = (video.get("manual_caption") or "").strip()

    if transcript:
        parts.append(f"\nSPOKEN CONTENT (transcript):\n{transcript}")
    if caption:
        parts.append(f"\nCAPTION / POST TEXT:\n{caption}")
    if manual and manual not in caption:
        parts.append(f"\nMANUAL INPUT (subtitles/notes):\n{manual}")

    if not transcript and not caption and not manual:
        parts.append("\n[No content could be extracted for this video]")

    return "\n".join(parts)


def analyze_videos(videos: list, topic: str, options: dict, api_key: str) -> dict:
    """
    Main analysis function. Sends all video content to Claude and returns
    structured insights.
    """
    client = anthropic.Anthropic(api_key=api_key)

    # Build combined context
    video_blocks = []
    for i, v in enumerate(videos, 1):
        video_blocks.append(f"━━━ VIDEO {i} ━━━\n{build_video_context(v)}")

    all_content = "\n\n".join(video_blocks)

    do_per_video = options.get("per_video", True)
    do_comparison = options.get("comparison", True)
    do_synthesis = options.get("synthesis", True)
    do_research = options.get("research", True)

    # Build the analysis prompt
    system_prompt = """You are an expert analyst specializing in self-improvement, productivity, mental health, and mindset content. 
You extract actionable insights from video transcripts and captions with precision and depth.
Your analysis is always structured, practical, and honest — noting when content is vague, pseudoscientific, or genuinely useful.
Format your output in clean Markdown."""

    sections_requested = []
    if do_per_video:
        sections_requested.append("""## 📹 PER-VIDEO BREAKDOWN
For each video, provide:
- **Core Message** (1-2 sentences: what is the creator's main point?)
- **Methods & Techniques Mentioned** (bullet list — specific, actionable items only)
- **Key Quotes or Phrases** (if any stand out)
- **Content Quality Note** (is this evidence-based? anecdotal? motivational fluff? genuinely novel?)""")

    if do_comparison and len(videos) > 1:
        sections_requested.append("""## ⚖️ CROSS-VIDEO COMPARISON
- **Where they agree** (methods/ideas that appear across multiple videos)
- **Where they differ or contradict** (conflicting advice — flag this clearly)
- **Unique contributions** (what each video offers that others don't)
- **Consensus score** (for each key method, how many videos support it: e.g. "3/4 videos recommend X")""")

    if do_synthesis:
        sections_requested.append("""## 🧠 SYNTHESIZED BEST-OF INSIGHTS
The definitive action list derived from ALL videos combined:
- Rank the top 5-8 most actionable, evidence-supported methods
- For each: explain WHY it's worth doing (not just what it is)
- Flag any methods that sound appealing but lack support
- Add a "Start here" recommendation for someone overwhelmed""")

    if do_research:
        sections_requested.append("""## 🔬 ADDITIONAL CONTEXT & RESEARCH
Based on your knowledge:
- Validate or challenge the methods mentioned (what does research actually say?)
- Fill gaps the videos didn't cover but should have
- Name any well-established frameworks or researchers relevant to this topic
- Suggest 2-3 things the person could explore next""")

    sections_requested.append("""## ✅ QUICK REFERENCE CARD
A compact summary card:
- **Topic:** [topic]
- **Videos analyzed:** [count]
- **Top 3 takeaways** (one sentence each)
- **One thing to do today**
- **One misconception to drop**""")

    user_prompt = f"""I've saved several videos on the topic of: **{topic}**

Here is the content from each video:

{all_content}

Please analyze all of this content and produce the following sections:

{chr(10).join(sections_requested)}

Be specific and practical. If a video had no extractable content, note that but still include it in comparisons if possible.
Replace "[topic]" and "[count]" in the Quick Reference Card with actual values."""

    # Call Claude
    message = client.messages.create(
        model="claude-opus-4-5",
        max_tokens=4096,
        messages=[
            {"role": "user", "content": user_prompt}
        ],
        system=system_prompt
    )

    markdown_output = message.content[0].text

    return {
        "markdown": markdown_output,
        "topic": topic,
        "video_count": len(videos),
        "tokens_used": message.usage.input_tokens + message.usage.output_tokens
    }
