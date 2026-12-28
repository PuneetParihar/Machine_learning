import { GoogleGenAI } from "@google/genai";
import { createServiceRoleClient } from "@/lib/supabase/server";

const ai = new GoogleGenAI({
    apiKey: process.env.GEMINI_API_KEY!,
});

interface CourseMatch {
  readonly id: string;
  readonly course_name: string;
  readonly course_link: string;
  readonly content: string;
  readonly metadata: Record<string, unknown>;
  readonly similarity: number;
}


export async function retrieveRelevantCourses(
  query: string,
  matchCount: number = 5,
  matchThreshold: number = 0.3
): Promise<ReadonlyArray<CourseMatch>> {
  // Generate embedding for the query
  console.log("query",query)
  const embeddingResponse =  await fetch("http://localhost:8000/embed",{
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      text: query
    })
  });
  const embeddingData = await embeddingResponse.json();
  const queryEmbedding = embeddingData.embedding;
  console.log("Query embedding generated:", queryEmbedding.length)
  console.log("Query embedding generated:", embeddingData)

  // Query Supabase for similar courses
  const supabase = await createServiceRoleClient();
  const { data, error } = await supabase.rpc("match_courses", {
    query_embedding: JSON.stringify(queryEmbedding),
    match_threshold: matchThreshold,
    match_count: matchCount,
  });

  if (error) {
    console.error("Error querying course embeddings:", error);
    return [];
  }

  return data as ReadonlyArray<CourseMatch>;
}

export function formatCoursesForPrompt(
  courses: ReadonlyArray<CourseMatch>
): string {
  if (courses.length === 0) {
    return "No relevant courses found in the knowledge base.";
  }

  return courses
    .map(
      (course, i) =>
        `[Course ${i + 1}]\n${course.content}\nRelevance: ${(course.similarity * 100).toFixed(1)}%`
    )
    .join("\n\n");
}