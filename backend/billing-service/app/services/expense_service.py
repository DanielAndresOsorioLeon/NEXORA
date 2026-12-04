"""
Expense Service - Lógica de negocio para gastos
FASE 5.4 - Billing Service
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, desc, func
from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional, Tuple
from uuid import UUID
import logging

from app.models import Expense, AuditLog, ExpenseStatus
from app.schemas import (
    CreateExpenseRequest,
    UpdateExpenseRequest,
    ExpenseResponse,
    ExpenseListResponse,
    ExpenseSummaryResponse,
)
from app.core.exceptions import (
    ResourceNotFound,
    InvalidAmount,
    InvalidStatus,
    MultiTenantViolation,
)

logger = logging.getLogger(__name__)

class ExpenseService:
    """Servicio para gestionar gastos"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_expense(
        self,
        request: CreateExpenseRequest,
        organization_id: UUID
    ) -> ExpenseResponse:
        """Crear nuevo gasto"""
        # Validar multi-tenant
        if request.organization_id != organization_id:
            raise MultiTenantViolation()
        
        # Validar monto
        if request.amount <= 0:
            raise InvalidAmount()
        
        # Crear gasto
        expense = Expense(
            organization_id=request.organization_id,
            condominium_id=request.condominium_id,
            vendor_id=request.vendor_id,
            category=request.category.value,
            description=request.description,
            amount=request.amount,
            currency=request.currency,
            expense_date=request.expense_date,
            due_date=request.due_date,
            status=ExpenseStatus.PENDING.value,
            created_by=request.created_by,
        )
        
        self.db.add(expense)
        self.db.commit()
        self.db.refresh(expense)
        
        logger.info(f"Expense created: {expense.id}")
        self._create_audit_log(
            organization_id,
            "EXPENSE",
            expense.id,
            "CREATE",
            request.created_by,
            new_values=self._model_to_dict(expense)
        )
        
        return ExpenseResponse.from_orm(expense)
    
    def get_expense(
        self,
        expense_id: UUID,
        organization_id: UUID
    ) -> ExpenseResponse:
        """Obtener gasto por ID"""
        expense = self.db.query(Expense).filter(
            and_(
                Expense.id == expense_id,
                Expense.organization_id == organization_id,
                Expense.deleted_at.is_(None)
            )
        ).first()
        
        if not expense:
            raise ResourceNotFound("Expense")
        
        return ExpenseResponse.from_orm(expense)
    
    def list_expenses(
        self,
        organization_id: UUID,
        skip: int = 0,
        limit: int = 10,
        status: Optional[str] = None,
        category: Optional[str] = None,
    ) -> Tuple[List[ExpenseListResponse], int]:
        """Listar gastos con filtros"""
        query = self.db.query(Expense).filter(
            and_(
                Expense.organization_id == organization_id,
                Expense.deleted_at.is_(None)
            )
        )
        
        if status:
            query = query.filter(Expense.status == status)
        
        if category:
            query = query.filter(Expense.category == category)
        
        total = query.count()
        
        expenses = query.order_by(
            desc(Expense.created_at)
        ).offset(skip).limit(limit).all()
        
        return [ExpenseListResponse.from_orm(e) for e in expenses], total
    
    def update_expense(
        self,
        expense_id: UUID,
        request: UpdateExpenseRequest,
        organization_id: UUID,
        user_id: UUID
    ) -> ExpenseResponse:
        """Actualizar gasto"""
        expense = self.db.query(Expense).filter(
            and_(
                Expense.id == expense_id,
                Expense.organization_id == organization_id,
                Expense.deleted_at.is_(None)
            )
        ).first()
        
        if not expense:
            raise ResourceNotFound("Expense")
        
        # No permitir actualizar si ya está aprobado o pagado
        if expense.status in [ExpenseStatus.APPROVED.value, ExpenseStatus.PAID.value]:
            raise InvalidStatus("Cannot update approved or paid expense")
        
        old_values = self._model_to_dict(expense)
        
        # Actualizar campos
        if request.category:
            expense.category = request.category.value
        if request.description:
            expense.description = request.description
        if request.amount:
            if request.amount <= 0:
                raise InvalidAmount()
            expense.amount = request.amount
        if request.due_date:
            expense.due_date = request.due_date
        if request.notes:
            expense.notes = request.notes
        
        expense.updated_at = datetime.utcnow()
        expense.version += 1
        
        self.db.commit()
        self.db.refresh(expense)
        
        logger.info(f"Expense updated: {expense.id}")
        self._create_audit_log(
            organization_id,
            "EXPENSE",
            expense.id,
            "UPDATE",
            user_id,
            old_values=old_values,
            new_values=self._model_to_dict(expense)
        )
        
        return ExpenseResponse.from_orm(expense)
    
    def approve_expense(
        self,
        expense_id: UUID,
        organization_id: UUID,
        approved_by: UUID
    ) -> ExpenseResponse:
        """Aprobar gasto"""
        expense = self.db.query(Expense).filter(
            and_(
                Expense.id == expense_id,
                Expense.organization_id == organization_id,
                Expense.deleted_at.is_(None)
            )
        ).first()
        
        if not expense:
            raise ResourceNotFound("Expense")
        
        old_status = expense.status
        expense.approve(approved_by)
        self.db.commit()
        self.db.refresh(expense)
        
        logger.info(f"Expense approved: {expense.id}")
        self._create_audit_log(
            organization_id,
            "EXPENSE",
            expense.id,
            "APPROVE",
            approved_by,
            old_values={"status": old_status},
            new_values={"status": expense.status}
        )
        
        return ExpenseResponse.from_orm(expense)
    
    def reject_expense(
        self,
        expense_id: UUID,
        organization_id: UUID,
        rejected_by: UUID,
        notes: Optional[str] = None
    ) -> ExpenseResponse:
        """Rechazar gasto"""
        expense = self.db.query(Expense).filter(
            and_(
                Expense.id == expense_id,
                Expense.organization_id == organization_id,
                Expense.deleted_at.is_(None)
            )
        ).first()
        
        if not expense:
            raise ResourceNotFound("Expense")
        
        old_status = expense.status
        expense.reject()
        if notes:
            expense.notes = notes
        
        self.db.commit()
        self.db.refresh(expense)
        
        logger.info(f"Expense rejected: {expense.id}")
        self._create_audit_log(
            organization_id,
            "EXPENSE",
            expense.id,
            "REJECT",
            rejected_by,
            old_values={"status": old_status},
            new_values={"status": expense.status}
        )
        
        return ExpenseResponse.from_orm(expense)
    
    def delete_expense(
        self,
        expense_id: UUID,
        organization_id: UUID,
        deleted_by: UUID
    ) -> None:
        """Eliminar gasto (soft delete)"""
        expense = self.db.query(Expense).filter(
            and_(
                Expense.id == expense_id,
                Expense.organization_id == organization_id,
                Expense.deleted_at.is_(None)
            )
        ).first()
        
        if not expense:
            raise ResourceNotFound("Expense")
        
        old_values = self._model_to_dict(expense)
        expense.soft_delete()
        
        self.db.commit()
        
        logger.info(f"Expense deleted: {expense.id}")
        self._create_audit_log(
            organization_id,
            "EXPENSE",
            expense.id,
            "DELETE",
            deleted_by,
            old_values=old_values,
            new_values={"deleted_at": str(expense.deleted_at)}
        )
    
    def get_expense_summary(
        self,
        organization_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> ExpenseSummaryResponse:
        """Obtener resumen de gastos"""
        query = self.db.query(Expense).filter(
            and_(
                Expense.organization_id == organization_id,
                Expense.deleted_at.is_(None)
            )
        )
        
        if start_date:
            query = query.filter(Expense.expense_date >= start_date)
        if end_date:
            query = query.filter(Expense.expense_date <= end_date)
        
        expenses = query.all()
        
        by_status = {}
        by_category = {}
        total_by_month = {}
        
        for expense in expenses:
            # By status
            status = expense.status
            if status not in by_status:
                by_status[status] = {"count": 0, "amount": Decimal(0)}
            by_status[status]["count"] += 1
            by_status[status]["amount"] += expense.amount
            
            # By category
            category = expense.category
            if category not in by_category:
                by_category[category] = {"count": 0, "amount": Decimal(0)}
            by_category[category]["count"] += 1
            by_category[category]["amount"] += expense.amount
            
            # By month
            month_key = expense.expense_date.strftime("%Y-%m")
            if month_key not in total_by_month:
                total_by_month[month_key] = Decimal(0)
            total_by_month[month_key] += expense.amount
        
        total_amount = sum(e.amount for e in expenses)
        pending_amount = sum(
            e.amount for e in expenses if e.status == ExpenseStatus.PENDING.value
        )
        approved_amount = sum(
            e.amount for e in expenses if e.status == ExpenseStatus.APPROVED.value
        )
        paid_amount = sum(
            e.amount for e in expenses if e.status == ExpenseStatus.PAID.value
        )
        
        return ExpenseSummaryResponse(
            total_expenses=len(expenses),
            total_amount=total_amount,
            pending_amount=pending_amount,
            approved_amount=approved_amount,
            paid_amount=paid_amount,
            by_status=by_status,
            by_category=by_category,
            by_month=total_by_month
        )
    
    def _model_to_dict(self, expense: Expense) -> dict:
        """Convertir modelo a diccionario"""
        return {
            "id": str(expense.id),
            "category": expense.category,
            "description": expense.description,
            "amount": float(expense.amount),
            "expense_date": str(expense.expense_date),
            "status": expense.status,
            "created_at": str(expense.created_at),
        }
    
    def _create_audit_log(
        self,
        organization_id: UUID,
        entity_type: str,
        entity_id: UUID,
        action: str,
        user_id: UUID,
        old_values: Optional[dict] = None,
        new_values: Optional[dict] = None,
        ip_address: Optional[str] = None
    ) -> None:
        """Crear log de auditoría"""
        audit_log = AuditLog.create_log(
            organization_id=organization_id,
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            user_id=user_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address
        )
        
        self.db.add(audit_log)
        self.db.commit()
