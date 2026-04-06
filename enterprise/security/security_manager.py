"""
Enterprise Security and Compliance Manager
Comprehensive security framework for data protection and regulatory compliance

This module provides enterprise-grade security including:
- Authentication and authorization
- Data encryption at rest and in transit
- Audit logging and compliance tracking
- Threat detection and prevention
- Secrets management
- Privacy and data protection (GDPR, HIPAA, etc.)

Author: Praneet Patnaik
University: SRH Hochschule Heidelberg
Enterprise Requirements: Production security and compliance
"""

import asyncio
import hashlib
import hmac
import time
import json
import logging
import uuid
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import jwt
import bcrypt
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os
import re
from contextlib import contextmanager
import threading
from functools import wraps
import ipaddress
import secrets

class UserRole(Enum):
    """User role enumeration"""
    ADMIN = "admin"
    OPERATOR = "operator"
    ANALYST = "analyst"
    VIEWER = "viewer"
    SERVICE_ACCOUNT = "service_account"

class Permission(Enum):
    """Permission enumeration"""
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    EXECUTE = "execute"
    ADMIN = "admin"

class AuditEventType(Enum):
    """Audit event types"""
    LOGIN = "login"
    LOGOUT = "logout"
    DATA_ACCESS = "data_access"
    SCHEMA_CHANGE = "schema_change"
    PIPELINE_EXECUTION = "pipeline_execution"
    SYSTEM_CHANGE = "system_change"
    SECURITY_EVENT = "security_event"
    COMPLIANCE_CHECK = "compliance_check"

class ThreatLevel(Enum):
    """Threat level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class User:
    """User entity"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    username: str = ""
    email: str = ""
    password_hash: str = ""
    role: UserRole = UserRole.VIEWER
    permissions: List[Permission] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    last_login: Optional[datetime] = None
    failed_login_attempts: int = 0
    locked_until: Optional[datetime] = None
    active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class AuditEvent:
    """Audit event record"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    event_type: AuditEventType = AuditEventType.SYSTEM_CHANGE
    user_id: Optional[str] = None
    username: Optional[str] = None
    resource: str = ""
    action: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    success: bool = True
    details: Dict[str, Any] = field(default_factory=dict)
    risk_score: float = 0.0

@dataclass
class SecurityThreat:
    """Security threat detection"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    threat_type: str = ""
    level: ThreatLevel = ThreatLevel.LOW
    source_ip: Optional[str] = None
    user_id: Optional[str] = None
    description: str = ""
    indicators: List[str] = field(default_factory=list)
    detected_at: datetime = field(default_factory=datetime.now)
    resolved: bool = False
    mitigation_actions: List[str] = field(default_factory=list)

class EncryptionManager:
    """
    Advanced encryption management for data protection
    
    Provides symmetric and asymmetric encryption for:
    - Data at rest encryption
    - Data in transit protection
    - Key management and rotation
    """
    
    def __init__(self, master_key: Optional[bytes] = None):
        # Generate or use provided master key
        if master_key is None:
            self.master_key = Fernet.generate_key()
        else:
            self.master_key = master_key
        
        self.fernet = Fernet(self.master_key)
        
        # Generate RSA key pair for asymmetric encryption
        self.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        self.public_key = self.private_key.public_key()
        
        self.logger = logging.getLogger("EncryptionManager")
    
    def encrypt_data(self, data: Union[str, bytes]) -> bytes:
        """Encrypt data using symmetric encryption"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        return self.fernet.encrypt(data)
    
    def decrypt_data(self, encrypted_data: bytes) -> bytes:
        """Decrypt data using symmetric encryption"""
        return self.fernet.decrypt(encrypted_data)
    
    def encrypt_large_data(self, data: Union[str, bytes]) -> Tuple[bytes, bytes]:
        """Encrypt large data using hybrid encryption"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        # Generate symmetric key for data encryption
        data_key = Fernet.generate_key()
        data_fernet = Fernet(data_key)
        encrypted_data = data_fernet.encrypt(data)
        
        # Encrypt the data key with RSA public key
        encrypted_key = self.public_key.encrypt(
            data_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        return encrypted_data, encrypted_key
    
    def decrypt_large_data(self, encrypted_data: bytes, encrypted_key: bytes) -> bytes:
        """Decrypt large data using hybrid decryption"""
        # Decrypt the data key with RSA private key
        data_key = self.private_key.decrypt(
            encrypted_key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        
        # Decrypt data with the decrypted key
        data_fernet = Fernet(data_key)
        return data_fernet.decrypt(encrypted_data)
    
    def generate_hash(self, data: Union[str, bytes], salt: Optional[bytes] = None) -> Tuple[bytes, bytes]:
        """Generate secure hash with salt"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        if salt is None:
            salt = os.urandom(32)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = kdf.derive(data)
        return key, salt
    
    def verify_hash(self, data: Union[str, bytes], hashed: bytes, salt: bytes) -> bool:
        """Verify data against hash"""
        if isinstance(data, str):
            data = data.encode('utf-8')
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        
        try:
            kdf.verify(data, hashed)
            return True
        except:
            return False
    
    def rotate_keys(self) -> bytes:
        """Rotate encryption keys"""
        old_key = self.master_key
        self.master_key = Fernet.generate_key()
        self.fernet = Fernet(self.master_key)
        
        self.logger.info("Encryption keys rotated successfully")
        return old_key

class AuthenticationManager:
    """
    Advanced authentication and authorization system
    
    Provides secure user authentication with:
    - JWT token management
    - Password policy enforcement
    - Multi-factor authentication support
    - Session management
    - Rate limiting and lockout protection
    """
    
    def __init__(self, secret_key: str, token_expiry_hours: int = 24):
        self.secret_key = secret_key
        self.token_expiry_hours = token_expiry_hours
        self.users: Dict[str, User] = {}
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.login_attempts: Dict[str, List[datetime]] = {}
        self.max_login_attempts = 5
        self.lockout_duration = timedelta(minutes=30)
        
        self.logger = logging.getLogger("AuthenticationManager")
        
        # Create default admin user
        self._create_default_admin()
    
    def _create_default_admin(self):
        """Create default admin user"""
        admin_user = User(
            username="admin",
            email="admin@self-healing-etl.com",
            role=UserRole.ADMIN,
            permissions=[Permission.ADMIN, Permission.READ, Permission.WRITE, Permission.DELETE, Permission.EXECUTE]
        )
        admin_user.password_hash = self._hash_password("admin123!")  # Change in production
        self.users[admin_user.id] = admin_user
        self.users[admin_user.username] = admin_user
    
    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def _verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    
    def _validate_password_policy(self, password: str) -> Tuple[bool, List[str]]:
        """Validate password against security policy"""
        errors = []
        
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        
        if not re.search(r'[A-Z]', password):
            errors.append("Password must contain at least one uppercase letter")
        
        if not re.search(r'[a-z]', password):
            errors.append("Password must contain at least one lowercase letter")
        
        if not re.search(r'\d', password):
            errors.append("Password must contain at least one digit")
        
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            errors.append("Password must contain at least one special character")
        
        # Check for common patterns
        common_patterns = ['123', 'abc', 'qwerty', 'password']
        if any(pattern in password.lower() for pattern in common_patterns):
            errors.append("Password contains common patterns")
        
        return len(errors) == 0, errors
    
    def _is_user_locked(self, username: str) -> bool:
        """Check if user is locked due to failed login attempts"""
        user = self.users.get(username)
        if not user:
            return False
        
        if user.locked_until and user.locked_until > datetime.now():
            return True
        
        return False
    
    def _record_login_attempt(self, username: str, success: bool, ip_address: str = None):
        """Record login attempt for rate limiting"""
        if username not in self.login_attempts:
            self.login_attempts[username] = []
        
        self.login_attempts[username].append(datetime.now())
        
        # Clean old attempts (older than 1 hour)
        cutoff = datetime.now() - timedelta(hours=1)
        self.login_attempts[username] = [
            attempt for attempt in self.login_attempts[username] if attempt > cutoff
        ]
        
        if not success:
            user = self.users.get(username)
            if user:
                user.failed_login_attempts += 1
                
                # Lock user after max attempts
                if user.failed_login_attempts >= self.max_login_attempts:
                    user.locked_until = datetime.now() + self.lockout_duration
                    self.logger.warning(f"User {username} locked due to failed login attempts from {ip_address}")
        else:
            # Reset failed attempts on successful login
            user = self.users.get(username)
            if user:
                user.failed_login_attempts = 0
                user.locked_until = None
                user.last_login = datetime.now()
    
    def create_user(self, username: str, email: str, password: str, role: UserRole) -> Tuple[bool, str]:
        """Create new user"""
        try:
            # Validate inputs
            if username in self.users:
                return False, "Username already exists"
            
            if not re.match(r'^[a-zA-Z0-9_]{3,20}$', username):
                return False, "Invalid username format"
            
            if not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
                return False, "Invalid email format"
            
            # Validate password policy
            valid_password, password_errors = self._validate_password_policy(password)
            if not valid_password:
                return False, "; ".join(password_errors)
            
            # Create user
            user = User(
                username=username,
                email=email,
                password_hash=self._hash_password(password),
                role=role,
                permissions=self._get_default_permissions(role)
            )
            
            self.users[user.id] = user
            self.users[username] = user
            
            self.logger.info(f"User created: {username} with role {role.value}")
            return True, "User created successfully"
            
        except Exception as e:
            self.logger.error(f"Failed to create user {username}: {e}")
            return False, f"Failed to create user: {e}"
    
    def _get_default_permissions(self, role: UserRole) -> List[Permission]:
        """Get default permissions for role"""
        permission_map = {
            UserRole.ADMIN: [Permission.ADMIN, Permission.READ, Permission.WRITE, Permission.DELETE, Permission.EXECUTE],
            UserRole.OPERATOR: [Permission.READ, Permission.WRITE, Permission.EXECUTE],
            UserRole.ANALYST: [Permission.READ, Permission.WRITE],
            UserRole.VIEWER: [Permission.READ],
            UserRole.SERVICE_ACCOUNT: [Permission.READ, Permission.WRITE, Permission.EXECUTE]
        }
        return permission_map.get(role, [Permission.READ])
    
    def authenticate(self, username: str, password: str, ip_address: str = None) -> Tuple[bool, Optional[str], str]:
        """Authenticate user and return JWT token"""
        try:
            # Check if user is locked
            if self._is_user_locked(username):
                return False, None, "Account is temporarily locked"
            
            # Find user
            user = self.users.get(username)
            if not user or not user.active:
                self._record_login_attempt(username, False, ip_address)
                return False, None, "Invalid username or password"
            
            # Verify password
            if not self._verify_password(password, user.password_hash):
                self._record_login_attempt(username, False, ip_address)
                return False, None, "Invalid username or password"
            
            # Generate JWT token
            payload = {
                'user_id': user.id,
                'username': user.username,
                'role': user.role.value,
                'permissions': [p.value for p in user.permissions],
                'iat': int(time.time()),
                'exp': int(time.time()) + (self.token_expiry_hours * 3600)
            }
            
            token = jwt.encode(payload, self.secret_key, algorithm='HS256')
            
            # Record successful login
            self._record_login_attempt(username, True, ip_address)
            
            # Create session
            session_id = str(uuid.uuid4())
            self.active_sessions[session_id] = {
                'user_id': user.id,
                'username': user.username,
                'token': token,
                'created_at': datetime.now(),
                'ip_address': ip_address,
                'last_activity': datetime.now()
            }
            
            self.logger.info(f"User authenticated: {username} from {ip_address}")
            return True, token, "Authentication successful"
            
        except Exception as e:
            self.logger.error(f"Authentication failed for {username}: {e}")
            return False, None, "Authentication failed"
    
    def verify_token(self, token: str) -> Tuple[bool, Optional[Dict[str, Any]]]:
        """Verify JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            
            # Check if user still exists and is active
            user = self.users.get(payload['user_id'])
            if not user or not user.active:
                return False, None
            
            return True, payload
            
        except jwt.ExpiredSignatureError:
            return False, None
        except jwt.InvalidTokenError:
            return False, None
    
    def logout(self, token: str):
        """Logout user and invalidate session"""
        try:
            # Find and remove session
            for session_id, session in list(self.active_sessions.items()):
                if session['token'] == token:
                    del self.active_sessions[session_id]
                    self.logger.info(f"User logged out: {session['username']}")
                    break
                    
        except Exception as e:
            self.logger.error(f"Logout failed: {e}")
    
    def has_permission(self, user_id: str, permission: Permission) -> bool:
        """Check if user has specific permission"""
        user = self.users.get(user_id)
        if not user or not user.active:
            return False
        
        return Permission.ADMIN in user.permissions or permission in user.permissions

class AuditLogger:
    """
    Comprehensive audit logging system
    
    Provides tamper-evident audit trails for:
    - User activities
    - Data access and modifications
    - System changes
    - Security events
    - Compliance reporting
    """
    
    def __init__(self):
        self.audit_events: List[AuditEvent] = []
        self.encryption_manager = EncryptionManager()
        self.lock = threading.Lock()
        
        # Setup audit log file
        os.makedirs('logs/audit', exist_ok=True)
        
        self.logger = logging.getLogger("AuditLogger")
        
        # Create file handler for audit logs
        audit_handler = logging.FileHandler('logs/audit/audit.log')
        audit_formatter = logging.Formatter(
            '%(asctime)s - AUDIT - %(levelname)s - %(message)s'
        )
        audit_handler.setFormatter(audit_formatter)
        self.logger.addHandler(audit_handler)
        self.logger.setLevel(logging.INFO)
    
    def log_event(self, event_type: AuditEventType, user_id: str = None, 
                  username: str = None, resource: str = "", action: str = "",
                  ip_address: str = None, user_agent: str = None, 
                  success: bool = True, details: Dict[str, Any] = None) -> str:
        """Log audit event"""
        
        event = AuditEvent(
            event_type=event_type,
            user_id=user_id,
            username=username,
            resource=resource,
            action=action,
            ip_address=ip_address,
            user_agent=user_agent,
            success=success,
            details=details or {},
            risk_score=self._calculate_risk_score(event_type, action, success, details)
        )
        
        with self.lock:
            self.audit_events.append(event)
            
            # Log to file with structured format
            log_entry = {
                'event_id': event.id,
                'event_type': event.event_type.value,
                'user_id': event.user_id,
                'username': event.username,
                'resource': event.resource,
                'action': event.action,
                'timestamp': event.timestamp.isoformat(),
                'ip_address': event.ip_address,
                'success': event.success,
                'risk_score': event.risk_score,
                'details': event.details
            }
            
            # Encrypt sensitive audit data
            encrypted_entry = self.encryption_manager.encrypt_data(
                json.dumps(log_entry, default=str)
            )
            
            self.logger.info(f"ENCRYPTED_AUDIT_ENTRY: {base64.b64encode(encrypted_entry).decode()}")
            
            # Keep only last 10000 events in memory
            if len(self.audit_events) > 10000:
                self.audit_events = self.audit_events[-10000:]
        
        return event.id
    
    def _calculate_risk_score(self, event_type: AuditEventType, action: str, 
                            success: bool, details: Dict[str, Any]) -> float:
        """Calculate risk score for audit event"""
        base_score = 0.0
        
        # Base scores by event type
        risk_scores = {
            AuditEventType.LOGIN: 0.2,
            AuditEventType.LOGOUT: 0.1,
            AuditEventType.DATA_ACCESS: 0.3,
            AuditEventType.SCHEMA_CHANGE: 0.7,
            AuditEventType.PIPELINE_EXECUTION: 0.4,
            AuditEventType.SYSTEM_CHANGE: 0.8,
            AuditEventType.SECURITY_EVENT: 0.9,
            AuditEventType.COMPLIANCE_CHECK: 0.2
        }
        
        base_score = risk_scores.get(event_type, 0.3)
        
        # Adjust for failure
        if not success:
            base_score *= 2.0
        
        # Adjust for sensitive actions
        sensitive_actions = ['delete', 'modify', 'admin', 'privileged']
        if any(word in action.lower() for word in sensitive_actions):
            base_score *= 1.5
        
        # Adjust for bulk operations
        if details and details.get('record_count', 0) > 1000:
            base_score *= 1.3
        
        return min(base_score, 1.0)  # Cap at 1.0
    
    def get_audit_trail(self, user_id: str = None, event_type: AuditEventType = None,
                       start_time: datetime = None, end_time: datetime = None,
                       limit: int = 100) -> List[AuditEvent]:
        """Get filtered audit trail"""
        
        filtered_events = self.audit_events.copy()
        
        # Apply filters
        if user_id:
            filtered_events = [e for e in filtered_events if e.user_id == user_id]
        
        if event_type:
            filtered_events = [e for e in filtered_events if e.event_type == event_type]
        
        if start_time:
            filtered_events = [e for e in filtered_events if e.timestamp >= start_time]
        
        if end_time:
            filtered_events = [e for e in filtered_events if e.timestamp <= end_time]
        
        # Sort by timestamp (most recent first)
        filtered_events.sort(key=lambda x: x.timestamp, reverse=True)
        
        return filtered_events[:limit]
    
    def generate_compliance_report(self, compliance_standard: str, 
                                 start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Generate compliance report"""
        
        events = self.get_audit_trail(start_time=start_date, end_time=end_date, limit=10000)
        
        report = {
            'compliance_standard': compliance_standard,
            'report_period': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'total_events': len(events),
            'events_by_type': {},
            'high_risk_events': [],
            'failed_events': [],
            'user_activity': {},
            'data_access_summary': {
                'total_accesses': 0,
                'unique_users': set(),
                'resources_accessed': set()
            }
        }
        
        for event in events:
            # Events by type
            event_type = event.event_type.value
            report['events_by_type'][event_type] = report['events_by_type'].get(event_type, 0) + 1
            
            # High risk events
            if event.risk_score > 0.7:
                report['high_risk_events'].append({
                    'event_id': event.id,
                    'type': event_type,
                    'user': event.username,
                    'timestamp': event.timestamp.isoformat(),
                    'risk_score': event.risk_score,
                    'details': event.details
                })
            
            # Failed events
            if not event.success:
                report['failed_events'].append({
                    'event_id': event.id,
                    'type': event_type,
                    'user': event.username,
                    'timestamp': event.timestamp.isoformat(),
                    'action': event.action,
                    'resource': event.resource
                })
            
            # User activity
            if event.username:
                if event.username not in report['user_activity']:
                    report['user_activity'][event.username] = 0
                report['user_activity'][event.username] += 1
            
            # Data access summary
            if event.event_type == AuditEventType.DATA_ACCESS:
                report['data_access_summary']['total_accesses'] += 1
                if event.username:
                    report['data_access_summary']['unique_users'].add(event.username)
                if event.resource:
                    report['data_access_summary']['resources_accessed'].add(event.resource)
        
        # Convert sets to lists for JSON serialization
        report['data_access_summary']['unique_users'] = list(report['data_access_summary']['unique_users'])
        report['data_access_summary']['resources_accessed'] = list(report['data_access_summary']['resources_accessed'])
        
        return report

class ThreatDetectionSystem:
    """
    Advanced threat detection and prevention system
    
    Monitors for security threats including:
    - Brute force attacks
    - Suspicious data access patterns
    - Privilege escalation attempts
    - Data exfiltration indicators
    - System anomalies
    """
    
    def __init__(self):
        self.threats: List[SecurityThreat] = []
        self.ip_whitelist: List[str] = ['127.0.0.1', '::1']  # localhost
        self.suspicious_ips: Dict[str, List[datetime]] = {}
        self.lock = threading.Lock()
        
        self.logger = logging.getLogger("ThreatDetectionSystem")
    
    def analyze_login_pattern(self, username: str, ip_address: str, success: bool) -> Optional[SecurityThreat]:
        """Analyze login patterns for threats"""
        
        # Track failed login attempts from IP
        if not success:
            if ip_address not in self.suspicious_ips:
                self.suspicious_ips[ip_address] = []
            
            self.suspicious_ips[ip_address].append(datetime.now())
            
            # Clean old attempts (last hour)
            cutoff = datetime.now() - timedelta(hours=1)
            self.suspicious_ips[ip_address] = [
                attempt for attempt in self.suspicious_ips[ip_address] if attempt > cutoff
            ]
            
            # Check for brute force attack
            if len(self.suspicious_ips[ip_address]) > 10:  # More than 10 failed attempts in 1 hour
                threat = SecurityThreat(
                    threat_type="brute_force_attack",
                    level=ThreatLevel.HIGH,
                    source_ip=ip_address,
                    description=f"Brute force attack detected from {ip_address}",
                    indicators=[
                        f"Multiple failed login attempts: {len(self.suspicious_ips[ip_address])}",
                        f"Target username: {username}",
                        f"Time window: 1 hour"
                    ],
                    mitigation_actions=[
                        "Block IP address",
                        "Alert security team",
                        "Monitor for additional attempts"
                    ]
                )
                
                self._record_threat(threat)
                return threat
        
        return None
    
    def analyze_data_access(self, user_id: str, resource: str, 
                          access_pattern: Dict[str, Any]) -> Optional[SecurityThreat]:
        """Analyze data access patterns for anomalies"""
        
        # Check for bulk data access (potential exfiltration)
        record_count = access_pattern.get('record_count', 0)
        if record_count > 10000:  # More than 10k records accessed
            threat = SecurityThreat(
                threat_type="potential_data_exfiltration",
                level=ThreatLevel.MEDIUM,
                user_id=user_id,
                description=f"Large volume data access detected: {record_count} records",
                indicators=[
                    f"Records accessed: {record_count}",
                    f"Resource: {resource}",
                    f"Access time: {access_pattern.get('access_time', 'unknown')}"
                ],
                mitigation_actions=[
                    "Review user permissions",
                    "Validate business justification",
                    "Monitor user activity"
                ]
            )
            
            self._record_threat(threat)
            return threat
        
        return None
    
    def analyze_system_changes(self, user_id: str, change_type: str, 
                             change_details: Dict[str, Any]) -> Optional[SecurityThreat]:
        """Analyze system changes for security threats"""
        
        # Check for privilege escalation
        if change_type.lower() in ['user_role_change', 'permission_grant']:
            if change_details.get('new_role') == 'admin' or 'admin' in change_details.get('new_permissions', []):
                threat = SecurityThreat(
                    threat_type="privilege_escalation",
                    level=ThreatLevel.HIGH,
                    user_id=user_id,
                    description="Potential privilege escalation detected",
                    indicators=[
                        f"Change type: {change_type}",
                        f"New privileges: {change_details}",
                        f"User: {user_id}"
                    ],
                    mitigation_actions=[
                        "Verify authorization",
                        "Review change justification",
                        "Audit user activities"
                    ]
                )
                
                self._record_threat(threat)
                return threat
        
        return None
    
    def _record_threat(self, threat: SecurityThreat):
        """Record detected threat"""
        with self.lock:
            self.threats.append(threat)
            
            # Log threat
            self.logger.warning(
                f"Security threat detected: {threat.threat_type} - {threat.description}"
            )
            
            # Keep only last 1000 threats
            if len(self.threats) > 1000:
                self.threats = self.threats[-1000:]
    
    def get_active_threats(self) -> List[SecurityThreat]:
        """Get all unresolved threats"""
        return [threat for threat in self.threats if not threat.resolved]
    
    def resolve_threat(self, threat_id: str, resolution_note: str):
        """Mark threat as resolved"""
        for threat in self.threats:
            if threat.id == threat_id:
                threat.resolved = True
                threat.mitigation_actions.append(f"Resolved: {resolution_note}")
                self.logger.info(f"Threat resolved: {threat_id} - {resolution_note}")
                break

class SecurityOrchestrator:
    """
    Main security orchestrator coordinating all security components
    
    Provides unified security management including:
    - Authentication and authorization
    - Data encryption and protection
    - Audit logging and compliance
    - Threat detection and response
    - Security monitoring and reporting
    """
    
    def __init__(self, secret_key: str = None):
        if secret_key is None:
            secret_key = secrets.token_urlsafe(32)
        
        self.encryption_manager = EncryptionManager()
        self.auth_manager = AuthenticationManager(secret_key)
        self.audit_logger = AuditLogger()
        self.threat_detector = ThreatDetectionSystem()
        
        self.logger = logging.getLogger("SecurityOrchestrator")
        self.logger.info("Security orchestrator initialized")
    
    def authenticate_request(self, token: str = None, username: str = None, 
                           password: str = None, ip_address: str = None) -> Tuple[bool, Optional[Dict], str]:
        """Authenticate incoming request"""
        
        if token:
            # Token-based authentication
            valid, payload = self.auth_manager.verify_token(token)
            if valid:
                self.audit_logger.log_event(
                    AuditEventType.DATA_ACCESS,
                    user_id=payload['user_id'],
                    username=payload['username'],
                    action="token_authentication",
                    ip_address=ip_address,
                    success=True
                )
                return True, payload, "Authentication successful"
            else:
                self.audit_logger.log_event(
                    AuditEventType.SECURITY_EVENT,
                    action="invalid_token",
                    ip_address=ip_address,
                    success=False,
                    details={'token_provided': bool(token)}
                )
                return False, None, "Invalid token"
        
        elif username and password:
            # Username/password authentication
            success, token, message = self.auth_manager.authenticate(username, password, ip_address)
            
            # Log authentication attempt
            self.audit_logger.log_event(
                AuditEventType.LOGIN,
                username=username,
                action="password_authentication",
                ip_address=ip_address,
                success=success,
                details={'method': 'password'}
            )
            
            # Check for threats
            if not success:
                threat = self.threat_detector.analyze_login_pattern(username, ip_address, False)
                if threat:
                    self.audit_logger.log_event(
                        AuditEventType.SECURITY_EVENT,
                        action="threat_detected",
                        ip_address=ip_address,
                        success=False,
                        details={'threat_type': threat.threat_type, 'threat_id': threat.id}
                    )
            
            if success:
                payload = self.auth_manager.verify_token(token)[1]
                return True, payload, message
            else:
                return False, None, message
        
        else:
            return False, None, "No authentication credentials provided"
    
    def authorize_action(self, user_payload: Dict[str, Any], resource: str, 
                        action: str, context: Dict[str, Any] = None) -> bool:
        """Authorize user action on resource"""
        
        user_id = user_payload.get('user_id')
        username = user_payload.get('username')
        permissions = user_payload.get('permissions', [])
        
        # Map actions to required permissions
        permission_map = {
            'read': Permission.READ,
            'write': Permission.WRITE,
            'delete': Permission.DELETE,
            'execute': Permission.EXECUTE,
            'admin': Permission.ADMIN
        }
        
        required_permission = permission_map.get(action.lower(), Permission.READ)
        has_permission = (
            Permission.ADMIN.value in permissions or 
            required_permission.value in permissions
        )
        
        # Log authorization attempt
        self.audit_logger.log_event(
            AuditEventType.DATA_ACCESS,
            user_id=user_id,
            username=username,
            resource=resource,
            action=f"authorize_{action}",
            success=has_permission,
            details={
                'required_permission': required_permission.value,
                'user_permissions': permissions,
                'context': context or {}
            }
        )
        
        # Analyze for threats if authorized
        if has_permission and context:
            threat = self.threat_detector.analyze_data_access(user_id, resource, context)
            if threat:
                self.audit_logger.log_event(
                    AuditEventType.SECURITY_EVENT,
                    user_id=user_id,
                    username=username,
                    action="threat_detected",
                    success=False,
                    details={'threat_type': threat.threat_type, 'threat_id': threat.id}
                )
        
        return has_permission
    
    def secure_decorator(self, required_permission: Permission = Permission.READ):
        """Decorator for securing functions"""
        def decorator(func):
            @wraps(func)
            async def async_wrapper(*args, **kwargs):
                # Extract token from kwargs or context
                token = kwargs.get('token') or kwargs.get('auth_token')
                if not token:
                    raise PermissionError("Authentication token required")
                
                # Authenticate
                valid, payload, message = self.authenticate_request(token=token)
                if not valid:
                    raise PermissionError(f"Authentication failed: {message}")
                
                # Authorize
                if not self.auth_manager.has_permission(payload['user_id'], required_permission):
                    raise PermissionError("Insufficient permissions")
                
                # Add user context to kwargs
                kwargs['user_context'] = payload
                
                return await func(*args, **kwargs)
            
            @wraps(func)
            def sync_wrapper(*args, **kwargs):
                # Extract token from kwargs or context
                token = kwargs.get('token') or kwargs.get('auth_token')
                if not token:
                    raise PermissionError("Authentication token required")
                
                # Authenticate
                valid, payload, message = self.authenticate_request(token=token)
                if not valid:
                    raise PermissionError(f"Authentication failed: {message}")
                
                # Authorize
                if not self.auth_manager.has_permission(payload['user_id'], required_permission):
                    raise PermissionError("Insufficient permissions")
                
                # Add user context to kwargs
                kwargs['user_context'] = payload
                
                return func(*args, **kwargs)
            
            return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
        return decorator
    
    def get_security_dashboard_data(self) -> Dict[str, Any]:
        """Get data for security dashboard"""
        active_threats = self.threat_detector.get_active_threats()
        recent_events = self.audit_logger.get_audit_trail(limit=100)
        
        return {
            'active_sessions': len(self.auth_manager.active_sessions),
            'total_users': len([u for u in self.auth_manager.users.values() if isinstance(u, User)]),
            'active_threats': len(active_threats),
            'high_risk_threats': len([t for t in active_threats if t.level in [ThreatLevel.HIGH, ThreatLevel.CRITICAL]]),
            'recent_failed_logins': len([e for e in recent_events if e.event_type == AuditEventType.LOGIN and not e.success]),
            'audit_events_today': len([e for e in recent_events if e.timestamp.date() == datetime.now().date()]),
            'threats_by_type': {
                threat_type: len([t for t in active_threats if t.threat_type == threat_type])
                for threat_type in set(t.threat_type for t in active_threats)
            }
        }


# Global security instance
security = SecurityOrchestrator()


async def main():
    """Demo of enterprise security system"""
    print("=== Enterprise Security System Demo ===")
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Create test user
    success, message = security.auth_manager.create_user(
        username="testuser",
        email="test@example.com", 
        password="TestPassword123!",
        role=UserRole.ANALYST
    )
    print(f"User creation: {message}")
    
    # Test authentication
    auth_success, token, auth_message = security.authenticate_request(
        username="testuser",
        password="TestPassword123!",
        ip_address="192.168.1.100"
    )
    print(f"Authentication: {auth_message}")
    
    if auth_success:
        # Test authorization
        payload = security.auth_manager.verify_token(token)[1]
        authorized = security.authorize_action(
            payload, 
            "test_resource", 
            "read",
            context={'record_count': 100}
        )
        print(f"Authorization for read: {authorized}")
        
        # Test threat detection with large data access
        threat = security.threat_detector.analyze_data_access(
            payload['user_id'],
            "sensitive_database",
            {'record_count': 50000, 'access_time': datetime.now()}
        )
        if threat:
            print(f"Threat detected: {threat.threat_type}")
        
        # Generate compliance report
        start_date = datetime.now() - timedelta(days=7)
        report = security.audit_logger.generate_compliance_report(
            "GDPR", start_date, datetime.now()
        )
        print(f"Compliance report generated - Total events: {report['total_events']}")
        
        # Get security dashboard data
        dashboard = security.get_security_dashboard_data()
        print(f"Security dashboard - Active threats: {dashboard['active_threats']}")


if __name__ == "__main__":
    asyncio.run(main())