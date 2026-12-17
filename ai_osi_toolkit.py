"""
AI-Enabled OSI Model: Practical Simulation Toolkit for Junior Network Engineers
Companion script for: ai-osi-for-junior-engineers.md

Run this script directly with Python 3.10+ (zero external libraries required):
    python ai_osi_toolkit.py
"""

from dataclasses import dataclass
import math


# =====================================================================
# LAB 1: Layer 3 (Network) - Self-Healing SD-WAN SLA Path Selector
# =====================================================================
@dataclass
class WANLink:
    name: str
    isp: str
    latency_ms: float
    jitter_ms: float
    packet_loss_pct: float


@dataclass
class AppSLA:
    app_name: str
    max_latency_ms: float
    max_jitter_ms: float
    max_loss_pct: float


def ai_select_best_wan_path(links: list[WANLink], sla: AppSLA) -> dict:
    """
    Simulates an AI SD-WAN controller picking the healthiest link
    for a real-time application (like VoIP or Zoom).
    """
    healthy_links = []

    for link in links:
        meets_sla = (
            link.latency_ms <= sla.max_latency_ms
            and link.jitter_ms <= sla.max_jitter_ms
            and link.packet_loss_pct <= sla.max_loss_pct
        )
        if meets_sla:
            # Lower score means better health headroom
            health_score = (
                (link.latency_ms / sla.max_latency_ms) * 0.5
                + (link.jitter_ms / sla.max_jitter_ms) * 0.3
                + (link.packet_loss_pct / max(sla.max_loss_pct, 0.01)) * 0.2
            )
            healthy_links.append((health_score, link))

    if not healthy_links:
        backup = min(links, key=lambda x: x.latency_ms)
        return {
            "decision": "FALLBACK_MODE",
            "selected_link": backup.name,
            "isp": backup.isp,
            "noc_alert": f"WARNING: All links breached SLA for {sla.app_name}!",
        }

    best_score, best_link = min(healthy_links, key=lambda item: item[0])
    return {
        "decision": "OPTIMAL_PATH_SELECTED",
        "app": sla.app_name,
        "selected_link": best_link.name,
        "isp": best_link.isp,
        "health_score": round(best_score, 3),
    }


# =====================================================================
# LAB 2: Layer 4 (Transport) - Pre-Loss AI Congestion Controller
# =====================================================================
class AICongestionController:
    """
    Simulates how AI watches Round-Trip Time (RTT) rising and gently
    reduces sending speed BEFORE router buffers overflow and drop packets.
    """

    def __init__(self, window_packets: int = 100, normal_rtt_ms: float = 10.0):
        self.window = window_packets
        self.normal_rtt = normal_rtt_ms
        self.last_rtt = normal_rtt_ms

    def process_telemetry(self, current_rtt_ms: float, dropped_packets: int) -> dict:
        rtt_spike = current_rtt_ms - self.last_rtt
        queue_delay = current_rtt_ms - self.normal_rtt
        self.last_rtt = current_rtt_ms

        if dropped_packets > 0:
            self.window = max(10, int(self.window * 0.5))
            action = "EMERGENCY_SLOWDOWN (Packet loss already happened)"
        elif queue_delay > 8.0 and rtt_spike > 2.5:
            self.window = max(20, int(self.window * 0.85))
            action = "AI_PREDICTIVE_SLOWDOWN (Prevented packet loss!)"
        elif queue_delay < 3.0:
            self.window += 5
            action = "SAFE_SPEED_INCREASE (Link is clear)"
        else:
            action = "HOLD_STEADY"

        return {
            "current_rtt_ms": current_rtt_ms,
            "dropped_packets": dropped_packets,
            "new_window_size": self.window,
            "ai_action": action,
        }


# =====================================================================
# LAB 3: Layer 7 (Application) - Semantic AI Prompt Firewall
# =====================================================================
def cosine_similarity(v1: list[float], v2: list[float]) -> float:
    dot = sum(a * b for a, b in zip(v1, v2))
    mag1 = math.sqrt(sum(a * a for a in v1))
    mag2 = math.sqrt(sum(b * b for b in v2))
    return dot / (mag1 * mag2) if mag1 and mag2 else 0.0


def ai_layer7_firewall(user_vector: list[float]) -> dict:
    """
    Simulates a Layer 7 AI Gateway checking whether incoming API traffic
    is a normal network troubleshooting query or a prompt-injection attack.
    """
    # Simplified 3D vectors: [Normal Tech Query, Billing Query, Hacker Prompt Injection]
    attack_pattern = [0.05, 0.05, 0.98]
    tech_ai_backend = [0.95, 0.10, 0.00]

    attack_similarity = cosine_similarity(user_vector, attack_pattern)
    if attack_similarity >= 0.85:
        return {
            "status": "403 FORBIDDEN",
            "action": "BLOCKED_BY_AI_WAF",
            "reason": f"Prompt injection detected (Similarity: {attack_similarity:.2f})",
        }

    tech_similarity = cosine_similarity(user_vector, tech_ai_backend)
    return {
        "status": "200 OK",
        "action": "ROUTED_TO_NETOPS_AI",
        "confidence": round(tech_similarity, 2),
    }


# =====================================================================
# Run All 3 Practical Scenarios
# =====================================================================
if __name__ == "__main__":
    print("=== LAB 1: Layer 3 AI SD-WAN Routing ===")
    zoom_sla = AppSLA("Corporate-Zoom-Calls", max_latency_ms=50.0, max_jitter_ms=10.0, max_loss_pct=0.5)
    wan_circuits = [
        WANLink("Circuit-A-Fiber", "Primary-ISP", latency_ms=45.0, jitter_ms=9.5, packet_loss_pct=0.2),
        WANLink("Circuit-B-5G", "Backup-5G-ISP", latency_ms=30.0, jitter_ms=2.8, packet_loss_pct=0.05),
    ]
    print(ai_select_best_wan_path(wan_circuits, zoom_sla))

    print("\n=== LAB 2: Layer 4 Pre-Loss AI Congestion Control ===")
    tcp_controller = AICongestionController(window_packets=100, normal_rtt_ms=10.0)
    for rtt, drops in [(11.0, 0), (14.0, 0), (21.5, 0), (13.0, 0)]:
        print(tcp_controller.process_telemetry(rtt, drops))

    print("\n=== LAB 3: Layer 7 AI Application Firewall ===")
    print("Normal Engineer Query:", ai_layer7_firewall([0.92, 0.08, 0.01]))
    print("Malicious Attack Query:", ai_layer7_firewall([0.04, 0.02, 0.97]))
