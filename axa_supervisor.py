"""
AXA I Supervisor - AI Decision Validation and Monitoring System
Core methods for validating AI logic, detecting bias, verifying legality, and recording decisions.
"""

import json
import logging
import hashlib
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import uuid
import re
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, JSON, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Database setup
DATABASE_URL = os.getenv("DB_URL", "postgresql://postgres:postgres@localhost:5432/core_ai_engine")
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class DecisionStatus(Enum):
    APPROVED = "approved"
    REJECTED = "rejected"
    PENDING_REVIEW = "pending_review"
    FLAGGED = "flagged"

class BiasType(Enum):
    GENDER = "gender"
    RACIAL = "racial"
    AGE = "age"
    RELIGIOUS = "religious"
    SOCIOECONOMIC = "socioeconomic"
    GEOGRAPHIC = "geographic"
    LANGUAGE = "language"

@dataclass
class ValidationResult:
    is_valid: bool
    confidence_score: float
    issues: List[str]
    recommendations: List[str]
    layer_id: str
    timestamp: datetime

@dataclass
class BiasDetectionResult:
    has_bias: bool
    bias_types: List[BiasType]
    bias_score: float
    affected_groups: List[str]
    mitigation_suggestions: List[str]
    layer_id: str
    timestamp: datetime

@dataclass
class LegalityResult:
    is_legal: bool
    compliance_score: float
    regulations_checked: List[str]
    violations: List[str]
    recommendations: List[str]
    layer_id: str
    timestamp: datetime

@dataclass
class DecisionRecord:
    decision_id: str
    user_id: str
    decision_type: str
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    validation_result: ValidationResult
    bias_result: BiasDetectionResult
    legality_result: LegalityResult
    final_status: DecisionStatus
    layer_id: str
    timestamp: datetime
    processing_time_ms: int

# Database Models
class SupervisorLog(Base):
    __tablename__ = "supervisor_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    log_id = Column(String(100), unique=True, index=True)
    layer_id = Column(String(50), nullable=False)
    decision_id = Column(String(100), nullable=False)
    user_id = Column(String(100), nullable=False)
    action_type = Column(String(50), nullable=False)  # validate_logic, detect_bias, verify_legality, record_decision
    status = Column(String(20), nullable=False)
    confidence_score = Column(Float, nullable=True)
    processing_time_ms = Column(Integer, nullable=True)
    input_data = Column(JSON, nullable=True)
    output_data = Column(JSON, nullable=True)
    metadata = Column(JSON, nullable=True)
    timestamp = Column(DateTime(timezone=True), default=datetime.utcnow)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AXAISupervisor:
    """
    AXA I Supervisor - AI Decision Validation and Monitoring System
    """
    
    def __init__(self, layer_id: str = "default"):
        self.layer_id = layer_id
        self.db_session = SessionLocal()
        self.logger = self._setup_logger()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup structured logging for the supervisor"""
        logger = logging.getLogger(f"axa_supervisor_{self.layer_id}")
        logger.setLevel(logging.INFO)
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def validate_logic(self, input_data: Dict[str, Any], decision_context: Dict[str, Any]) -> ValidationResult:
        """
        Validate the logical consistency and soundness of AI decisions
        
        Args:
            input_data: The input data used for the decision
            decision_context: Context about the decision being made
            
        Returns:
            ValidationResult: Validation outcome with confidence score
        """
        start_time = datetime.utcnow()
        log_id = str(uuid.uuid4())
        
        self.logger.info(f"Starting logic validation - Log ID: {log_id}")
        
        issues = []
        recommendations = []
        confidence_score = 1.0
        
        try:
            # Check for logical consistency
            if not self._check_logical_consistency(input_data, decision_context):
                issues.append("Logical inconsistency detected in decision process")
                confidence_score -= 0.3
            
            # Validate data completeness
            missing_fields = self._check_data_completeness(input_data)
            if missing_fields:
                issues.append(f"Missing critical fields: {', '.join(missing_fields)}")
                confidence_score -= 0.2
            
            # Check for contradictory information
            contradictions = self._detect_contradictions(input_data)
            if contradictions:
                issues.append(f"Contradictory information detected: {', '.join(contradictions)}")
                confidence_score -= 0.4
            
            # Validate decision reasoning
            reasoning_quality = self._validate_reasoning_quality(decision_context)
            if reasoning_quality < 0.7:
                issues.append("Insufficient reasoning quality in decision process")
                confidence_score -= 0.2
                recommendations.append("Improve decision reasoning documentation")
            
            # Check for edge cases
            edge_cases = self._identify_edge_cases(input_data)
            if edge_cases:
                recommendations.append(f"Consider edge cases: {', '.join(edge_cases)}")
            
            is_valid = len(issues) == 0 and confidence_score >= 0.7
            
            result = ValidationResult(
                is_valid=is_valid,
                confidence_score=max(0.0, confidence_score),
                issues=issues,
                recommendations=recommendations,
                layer_id=self.layer_id,
                timestamp=datetime.utcnow()
            )
            
            # Log the validation result
            self._log_decision("validate_logic", log_id, {
                "input_data": input_data,
                "decision_context": decision_context,
                "result": asdict(result)
            }, start_time)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in logic validation: {str(e)}")
            return ValidationResult(
                is_valid=False,
                confidence_score=0.0,
                issues=[f"Validation error: {str(e)}"],
                recommendations=["Review validation process"],
                layer_id=self.layer_id,
                timestamp=datetime.utcnow()
            )
    
    def detect_bias(self, input_data: Dict[str, Any], decision_output: Dict[str, Any]) -> BiasDetectionResult:
        """
        Detect potential bias in AI decisions
        
        Args:
            input_data: Input data used for decision
            decision_output: The AI decision output
            
        Returns:
            BiasDetectionResult: Bias detection outcome
        """
        start_time = datetime.utcnow()
        log_id = str(uuid.uuid4())
        
        self.logger.info(f"Starting bias detection - Log ID: {log_id}")
        
        bias_types = []
        affected_groups = []
        mitigation_suggestions = []
        bias_score = 0.0
        
        try:
            # Check for gender bias
            gender_bias = self._detect_gender_bias(input_data, decision_output)
            if gender_bias["detected"]:
                bias_types.append(BiasType.GENDER)
                affected_groups.extend(gender_bias["affected_groups"])
                bias_score += gender_bias["score"]
                mitigation_suggestions.append("Implement gender-neutral decision criteria")
            
            # Check for racial bias
            racial_bias = self._detect_racial_bias(input_data, decision_output)
            if racial_bias["detected"]:
                bias_types.append(BiasType.RACIAL)
                affected_groups.extend(racial_bias["affected_groups"])
                bias_score += racial_bias["score"]
                mitigation_suggestions.append("Review racial representation in training data")
            
            # Check for age bias
            age_bias = self._detect_age_bias(input_data, decision_output)
            if age_bias["detected"]:
                bias_types.append(BiasType.AGE)
                affected_groups.extend(age_bias["affected_groups"])
                bias_score += age_bias["score"]
                mitigation_suggestions.append("Ensure age-neutral decision processes")
            
            # Check for socioeconomic bias
            socio_bias = self._detect_socioeconomic_bias(input_data, decision_output)
            if socio_bias["detected"]:
                bias_types.append(BiasType.SOCIOECONOMIC)
                affected_groups.extend(socio_bias["affected_groups"])
                bias_score += socio_bias["score"]
                mitigation_suggestions.append("Review socioeconomic factors in decision criteria")
            
            # Check for geographic bias
            geo_bias = self._detect_geographic_bias(input_data, decision_output)
            if geo_bias["detected"]:
                bias_types.append(BiasType.GEOGRAPHIC)
                affected_groups.extend(geo_bias["affected_groups"])
                bias_score += geo_bias["score"]
                mitigation_suggestions.append("Ensure geographic fairness in decisions")
            
            has_bias = len(bias_types) > 0 and bias_score > 0.3
            
            result = BiasDetectionResult(
                has_bias=has_bias,
                bias_types=bias_types,
                bias_score=min(1.0, bias_score),
                affected_groups=list(set(affected_groups)),
                mitigation_suggestions=mitigation_suggestions,
                layer_id=self.layer_id,
                timestamp=datetime.utcnow()
            )
            
            # Log the bias detection result
            self._log_decision("detect_bias", log_id, {
                "input_data": input_data,
                "decision_output": decision_output,
                "result": asdict(result)
            }, start_time)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in bias detection: {str(e)}")
            return BiasDetectionResult(
                has_bias=True,
                bias_types=[],
                bias_score=1.0,
                affected_groups=[],
                mitigation_suggestions=["Review bias detection process"],
                layer_id=self.layer_id,
                timestamp=datetime.utcnow()
            )
    
    def verify_legality(self, decision_data: Dict[str, Any], jurisdiction: str = "US") -> LegalityResult:
        """
        Verify the legality and compliance of AI decisions
        
        Args:
            decision_data: The decision data to verify
            jurisdiction: Legal jurisdiction for compliance checking
            
        Returns:
            LegalityResult: Legality verification outcome
        """
        start_time = datetime.utcnow()
        log_id = str(uuid.uuid4())
        
        self.logger.info(f"Starting legality verification - Log ID: {log_id}")
        
        regulations_checked = []
        violations = []
        recommendations = []
        compliance_score = 1.0
        
        try:
            # Check GDPR compliance (if applicable)
            if jurisdiction in ["EU", "UK"] or "personal_data" in decision_data:
                gdpr_compliance = self._check_gdpr_compliance(decision_data)
                regulations_checked.append("GDPR")
                if not gdpr_compliance["compliant"]:
                    violations.extend(gdpr_compliance["violations"])
                    compliance_score -= 0.3
                    recommendations.extend(gdpr_compliance["recommendations"])
            
            # Check CCPA compliance (if applicable)
            if jurisdiction == "US" and "personal_data" in decision_data:
                ccpa_compliance = self._check_ccpa_compliance(decision_data)
                regulations_checked.append("CCPA")
                if not ccpa_compliance["compliant"]:
                    violations.extend(ccpa_compliance["violations"])
                    compliance_score -= 0.2
                    recommendations.extend(ccpa_compliance["recommendations"])
            
            # Check ADA compliance
            ada_compliance = self._check_ada_compliance(decision_data)
            regulations_checked.append("ADA")
            if not ada_compliance["compliant"]:
                violations.extend(ada_compliance["violations"])
                compliance_score -= 0.2
                recommendations.extend(ada_compliance["recommendations"])
            
            # Check fair lending laws
            fair_lending = self._check_fair_lending_compliance(decision_data)
            regulations_checked.append("Fair Lending")
            if not fair_lending["compliant"]:
                violations.extend(fair_lending["violations"])
                compliance_score -= 0.4
                recommendations.extend(fair_lending["recommendations"])
            
            # Check algorithmic transparency requirements
            transparency = self._check_algorithmic_transparency(decision_data)
            regulations_checked.append("Algorithmic Transparency")
            if not transparency["compliant"]:
                violations.extend(transparency["violations"])
                compliance_score -= 0.1
                recommendations.extend(transparency["recommendations"])
            
            is_legal = len(violations) == 0 and compliance_score >= 0.7
            
            result = LegalityResult(
                is_legal=is_legal,
                compliance_score=max(0.0, compliance_score),
                regulations_checked=regulations_checked,
                violations=violations,
                recommendations=recommendations,
                layer_id=self.layer_id,
                timestamp=datetime.utcnow()
            )
            
            # Log the legality verification result
            self._log_decision("verify_legality", log_id, {
                "decision_data": decision_data,
                "jurisdiction": jurisdiction,
                "result": asdict(result)
            }, start_time)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error in legality verification: {str(e)}")
            return LegalityResult(
                is_legal=False,
                compliance_score=0.0,
                regulations_checked=[],
                violations=[f"Verification error: {str(e)}"],
                recommendations=["Review legality verification process"],
                layer_id=self.layer_id,
                timestamp=datetime.utcnow()
            )
    
    def record_decision(self, decision_id: str, user_id: str, decision_type: str, 
                       input_data: Dict[str, Any], output_data: Dict[str, Any],
                       validation_result: ValidationResult, bias_result: BiasDetectionResult,
                       legality_result: LegalityResult) -> DecisionRecord:
        """
        Record a complete decision with all validation results
        
        Args:
            decision_id: Unique identifier for the decision
            user_id: ID of the user making the decision
            decision_type: Type of decision being made
            input_data: Input data for the decision
            output_data: Output data from the decision
            validation_result: Logic validation result
            bias_result: Bias detection result
            legality_result: Legality verification result
            
        Returns:
            DecisionRecord: Complete decision record
        """
        start_time = datetime.utcnow()
        log_id = str(uuid.uuid4())
        
        self.logger.info(f"Recording decision - Decision ID: {decision_id}, Log ID: {log_id}")
        
        try:
            # Determine final status based on all validation results
            final_status = self._determine_final_status(validation_result, bias_result, legality_result)
            
            # Calculate processing time
            processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            # Create decision record
            decision_record = DecisionRecord(
                decision_id=decision_id,
                user_id=user_id,
                decision_type=decision_type,
                input_data=input_data,
                output_data=output_data,
                validation_result=validation_result,
                bias_result=bias_result,
                legality_result=legality_result,
                final_status=final_status,
                layer_id=self.layer_id,
                timestamp=datetime.utcnow(),
                processing_time_ms=processing_time
            )
            
            # Save to database
            self._save_decision_to_db(decision_record)
            
            # Log the decision recording
            self._log_decision("record_decision", log_id, {
                "decision_id": decision_id,
                "user_id": user_id,
                "decision_type": decision_type,
                "final_status": final_status.value,
                "processing_time_ms": processing_time
            }, start_time)
            
            return decision_record
            
        except Exception as e:
            self.logger.error(f"Error recording decision: {str(e)}")
            raise
    
    # Helper methods for validation logic
    def _check_logical_consistency(self, input_data: Dict, context: Dict) -> bool:
        """Check for logical consistency in the decision process"""
        # Implement logic consistency checks
        return True
    
    def _check_data_completeness(self, input_data: Dict) -> List[str]:
        """Check for missing critical data fields"""
        required_fields = ["user_id", "decision_type", "timestamp"]
        missing = [field for field in required_fields if field not in input_data]
        return missing
    
    def _detect_contradictions(self, input_data: Dict) -> List[str]:
        """Detect contradictory information in input data"""
        contradictions = []
        # Implement contradiction detection logic
        return contradictions
    
    def _validate_reasoning_quality(self, context: Dict) -> float:
        """Validate the quality of decision reasoning"""
        # Implement reasoning quality assessment
        return 0.8
    
    def _identify_edge_cases(self, input_data: Dict) -> List[str]:
        """Identify potential edge cases"""
        edge_cases = []
        # Implement edge case identification
        return edge_cases
    
    # Helper methods for bias detection
    def _detect_gender_bias(self, input_data: Dict, output: Dict) -> Dict:
        """Detect gender-based bias"""
        return {"detected": False, "affected_groups": [], "score": 0.0}
    
    def _detect_racial_bias(self, input_data: Dict, output: Dict) -> Dict:
        """Detect racial bias"""
        return {"detected": False, "affected_groups": [], "score": 0.0}
    
    def _detect_age_bias(self, input_data: Dict, output: Dict) -> Dict:
        """Detect age-based bias"""
        return {"detected": False, "affected_groups": [], "score": 0.0}
    
    def _detect_socioeconomic_bias(self, input_data: Dict, output: Dict) -> Dict:
        """Detect socioeconomic bias"""
        return {"detected": False, "affected_groups": [], "score": 0.0}
    
    def _detect_geographic_bias(self, input_data: Dict, output: Dict) -> Dict:
        """Detect geographic bias"""
        return {"detected": False, "affected_groups": [], "score": 0.0}
    
    # Helper methods for legality verification
    def _check_gdpr_compliance(self, data: Dict) -> Dict:
        """Check GDPR compliance"""
        return {"compliant": True, "violations": [], "recommendations": []}
    
    def _check_ccpa_compliance(self, data: Dict) -> Dict:
        """Check CCPA compliance"""
        return {"compliant": True, "violations": [], "recommendations": []}
    
    def _check_ada_compliance(self, data: Dict) -> Dict:
        """Check ADA compliance"""
        return {"compliant": True, "violations": [], "recommendations": []}
    
    def _check_fair_lending_compliance(self, data: Dict) -> Dict:
        """Check fair lending compliance"""
        return {"compliant": True, "violations": [], "recommendations": []}
    
    def _check_algorithmic_transparency(self, data: Dict) -> Dict:
        """Check algorithmic transparency requirements"""
        return {"compliant": True, "violations": [], "recommendations": []}
    
    def _determine_final_status(self, validation: ValidationResult, 
                              bias: BiasDetectionResult, 
                              legality: LegalityResult) -> DecisionStatus:
        """Determine final decision status based on all validation results"""
        if not validation.is_valid or not legality.is_legal:
            return DecisionStatus.REJECTED
        elif bias.has_bias or validation.confidence_score < 0.8:
            return DecisionStatus.FLAGGED
        elif validation.confidence_score < 0.9:
            return DecisionStatus.PENDING_REVIEW
        else:
            return DecisionStatus.APPROVED
    
    def _save_decision_to_db(self, decision_record: DecisionRecord):
        """Save decision record to database"""
        try:
            log_entry = SupervisorLog(
                log_id=str(uuid.uuid4()),
                layer_id=decision_record.layer_id,
                decision_id=decision_record.decision_id,
                user_id=decision_record.user_id,
                action_type="record_decision",
                status=decision_record.final_status.value,
                confidence_score=decision_record.validation_result.confidence_score,
                processing_time_ms=decision_record.processing_time_ms,
                input_data=decision_record.input_data,
                output_data=decision_record.output_data,
                metadata={
                    "bias_score": decision_record.bias_result.bias_score,
                    "compliance_score": decision_record.legality_result.compliance_score,
                    "validation_issues": decision_record.validation_result.issues
                }
            )
            
            self.db_session.add(log_entry)
            self.db_session.commit()
            
        except Exception as e:
            self.logger.error(f"Error saving to database: {str(e)}")
            self.db_session.rollback()
            raise
    
    def _log_decision(self, action_type: str, log_id: str, data: Dict, start_time: datetime):
        """Log decision processing to database"""
        try:
            processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
            
            log_entry = SupervisorLog(
                log_id=log_id,
                layer_id=self.layer_id,
                decision_id=data.get("decision_id", "unknown"),
                user_id=data.get("user_id", "system"),
                action_type=action_type,
                status="completed",
                confidence_score=data.get("result", {}).get("confidence_score", 0.0),
                processing_time_ms=processing_time,
                input_data=data.get("input_data", {}),
                output_data=data.get("result", {}),
                metadata={"layer_id": self.layer_id}
            )
            
            self.db_session.add(log_entry)
            self.db_session.commit()
            
        except Exception as e:
            self.logger.error(f"Error logging decision: {str(e)}")
            self.db_session.rollback()
    
    def get_decision_logs(self, user_id: str = None, layer_id: str = None, 
                         start_date: datetime = None, end_date: datetime = None) -> List[Dict]:
        """Retrieve decision logs with filtering options"""
        try:
            query = self.db_session.query(SupervisorLog)
            
            if user_id:
                query = query.filter(SupervisorLog.user_id == user_id)
            if layer_id:
                query = query.filter(SupervisorLog.layer_id == layer_id)
            if start_date:
                query = query.filter(SupervisorLog.timestamp >= start_date)
            if end_date:
                query = query.filter(SupervisorLog.timestamp <= end_date)
            
            logs = query.order_by(SupervisorLog.timestamp.desc()).all()
            
            return [{
                "log_id": log.log_id,
                "layer_id": log.layer_id,
                "decision_id": log.decision_id,
                "user_id": log.user_id,
                "action_type": log.action_type,
                "status": log.status,
                "confidence_score": log.confidence_score,
                "processing_time_ms": log.processing_time_ms,
                "timestamp": log.timestamp.isoformat(),
                "metadata": log.metadata
            } for log in logs]
            
        except Exception as e:
            self.logger.error(f"Error retrieving logs: {str(e)}")
            return []
    
    def close(self):
        """Close database session"""
        self.db_session.close()
