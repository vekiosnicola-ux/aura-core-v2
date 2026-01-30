"""Swarm Mail integration for agent communication."""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import json
import os


class MessagePriority(Enum):
    """Message priority levels."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class MessageType(Enum):
    """Types of swarm messages."""
    TASK = "task"
    RESULT = "result"
    QUERY = "query"
    RESPONSE = "response"
    BROADCAST = "broadcast"
    DIRECT = "direct"


@dataclass
class SwarmMessage:
    """A message in the Swarm Mail system."""
    id: str
    from_agent: str
    to_agent: Optional[str]
    message_type: MessageType
    priority: MessagePriority
    content: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    thread_id: Optional[str] = None
    parent_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class SwarmMail:
    """Swarm Mail system for inter-agent communication."""
    
    def __init__(self, inbox_dir: str = ".swarm/mail"):
        self.inbox_dir = inbox_dir
        self.messages: List[SwarmMessage] = []
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure mail directories exist."""
        os.makedirs(f"{self.inbox_dir}/inbox", exist_ok=True)
        os.makedirs(f"{self.inbox_dir}/sent", exist_ok=True)
        os.makedirs(f"{self.inbox_dir}/archive", exist_ok=True)
    
    def send(
        self,
        from_agent: str,
        to_agent: Optional[str],
        message_type: MessageType,
        content: Dict[str, Any],
        priority: MessagePriority = MessagePriority.NORMAL,
        thread_id: Optional[str] = None,
        parent_id: Optional[str] = None,
    ) -> SwarmMessage:
        """Send a message to another agent or broadcast."""
        import uuid
        
        message = SwarmMessage(
            id=str(uuid.uuid4()),
            from_agent=from_agent,
            to_agent=to_agent,
            message_type=message_type,
            priority=priority,
            content=content,
            thread_id=thread_id,
            parent_id=parent_id,
        )
        
        self.messages.append(message)
        self._persist_message(message)
        
        return message
    
    def _persist_message(self, message: SwarmMessage):
        """Save message to disk."""
        filename = f"{message.id}.json"
        
        # Save to sender's sent folder
        sent_path = f"{self.inbox_dir}/sent/{message.from_agent}"
        os.makedirs(sent_path, exist_ok=True)
        with open(f"{sent_path}/{filename}", "w") as f:
            json.dump(self._message_to_dict(message), f, indent=2)
        
        # Save to recipient's inbox (or broadcast folder)
        if message.to_agent:
            inbox_path = f"{self.inbox_dir}/inbox/{message.to_agent}"
        else:
            inbox_path = f"{self.inbox_dir}/inbox/broadcast"
        
        os.makedirs(inbox_path, exist_ok=True)
        with open(f"{inbox_path}/{filename}", "w") as f:
            json.dump(self._message_to_dict(message), f, indent=2)
    
    def _message_to_dict(self, message: SwarmMessage) -> Dict[str, Any]:
        """Convert message to dictionary."""
        return {
            "id": message.id,
            "from": message.from_agent,
            "to": message.to_agent,
            "type": message.message_type.value,
            "priority": message.priority.value,
            "content": message.content,
            "timestamp": message.timestamp.isoformat(),
            "thread_id": message.thread_id,
            "parent_id": message.parent_id,
            "metadata": message.metadata,
        }
    
    def get_inbox(
        self,
        agent_id: str,
        message_type: Optional[MessageType] = None,
        priority: Optional[MessagePriority] = None,
        unread_only: bool = False,
    ) -> List[SwarmMessage]:
        """Get messages for an agent."""
        inbox_path = f"{self.inbox_dir}/inbox/{agent_id}"
        
        if not os.path.exists(inbox_path):
            return []
        
        messages = []
        for filename in os.listdir(inbox_path):
            if not filename.endswith(".json"):
                continue
            
            with open(f"{inbox_path}/{filename}", "r") as f:
                data = json.load(f)
                message = self._dict_to_message(data)
                
                # Apply filters
                if message_type and message.message_type != message_type:
                    continue
                if priority and message.priority != priority:
                    continue
                if unread_only and message.metadata.get("read", False):
                    continue
                
                messages.append(message)
        
        # Sort by priority and timestamp
        priority_order = {
            MessagePriority.CRITICAL: 0,
            MessagePriority.HIGH: 1,
            MessagePriority.NORMAL: 2,
            MessagePriority.LOW: 3,
        }
        messages.sort(key=lambda m: (priority_order[m.priority], m.timestamp))
        
        return messages
    
    def _dict_to_message(self, data: Dict[str, Any]) -> SwarmMessage:
        """Convert dictionary to message."""
        return SwarmMessage(
            id=data["id"],
            from_agent=data["from"],
            to_agent=data.get("to"),
            message_type=MessageType(data["type"]),
            priority=MessagePriority(data["priority"]),
            content=data["content"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            thread_id=data.get("thread_id"),
            parent_id=data.get("parent_id"),
            metadata=data.get("metadata", {}),
        )
    
    def mark_read(self, message_id: str, agent_id: str):
        """Mark a message as read."""
        inbox_path = f"{self.inbox_dir}/inbox/{agent_id}"
        message_path = f"{inbox_path}/{message_id}.json"
        
        if os.path.exists(message_path):
            with open(message_path, "r") as f:
                data = json.load(f)
            
            data["metadata"]["read"] = True
            data["metadata"]["read_at"] = datetime.now().isoformat()
            
            with open(message_path, "w") as f:
                json.dump(data, f, indent=2)
    
    def broadcast(
        self,
        from_agent: str,
        content: Dict[str, Any],
        priority: MessagePriority = MessagePriority.NORMAL,
    ) -> SwarmMessage:
        """Broadcast a message to all agents."""
        return self.send(
            from_agent=from_agent,
            to_agent=None,
            message_type=MessageType.BROADCAST,
            content=content,
            priority=priority,
        )
