package com.healthapp.ai.integration

import org.springframework.beans.factory.annotation.Value
import org.springframework.stereotype.Service
import org.springframework.web.reactive.function.client.WebClient
import reactor.core.publisher.Flux
import reactor.core.publisher.Mono

data class ChatRequest(
    val user_id: String,
    val session_id: String,
    val message: String
)

data class ChatResponse(
    val session_id: String,
    val response: String,
    val tokens_used: Int?,
    val latency_ms: Double?
)

@Service
class AIHealthAssistantClient(
    private val webClientBuilder: WebClient.Builder,
    @Value("\${ai.service.url}") private val serviceUrl: String,
    @Value("\${ai.service.api-key}") private val apiKey: String
) {
    private val webClient: WebClient = webClientBuilder
        .baseUrl(serviceUrl)
        .defaultHeader("X-Service-Key", apiKey)
        .build()

    fun sendMessage(userId: String, sessionId: String, message: String): Mono<ChatResponse> {
        val request = ChatRequest(userId, sessionId, message)
        
        return webClient.post()
            .uri("/api/chat")
            .bodyValue(request)
            .retrieve()
            .bodyToMono(ChatResponse::class.java)
    }

    fun streamMessage(userId: String, sessionId: String, message: String): Flux<String> {
        val request = ChatRequest(userId, sessionId, message)
        
        return webClient.post()
            .uri("/api/chat/stream")
            .bodyValue(request)
            .retrieve()
            .bodyToFlux(String::class.java) // Note: Adjust based on SSE EventSource Response format
    }
}
