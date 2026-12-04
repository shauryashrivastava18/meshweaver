
from task_router import TaskRouter

# Create the task router
router = TaskRouter()

# Add peers with their CPU usage
router.update_peer("Node_A", 65)
router.update_peer("Node_B", 22)
router.update_peer("Node_C", 48)

print("CPU Usage of Available Peers:")
for peer_id in router.peers:
    print(f"{peer_id}: {router.get_peer_load(peer_id)}%")

# Select the peer with the lowest CPU usage
selected_peer = router.select_peer()

print("\nSelected Peer:", selected_peer)
print("Reason: This peer has the lowest CPU usage.")
