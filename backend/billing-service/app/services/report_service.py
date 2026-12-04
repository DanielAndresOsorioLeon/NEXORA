"""
Report Service - Lógica de negocio para reportes
FASE 5.4 - Billing Service
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, func, desc
from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional, Dict, Any
from uuid import UUID
import logging

from app.models import Expense, Payment, Invoice, Vendor, AuditLog
from app.models import ExpenseStatus, PaymentStatus, InvoiceStatus

logger = logging.getLogger(__name__)

class ReportService:
    """Servicio para generar reportes"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_financial_summary(
        self,
        organization_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Obtener resumen financiero general"""
        # Filtros base
        filters = [
            Expense.organization_id == organization_id,
            Expense.deleted_at.is_(None)
        ]
        
        if start_date:
            filters.append(Expense.expense_date >= start_date)
        if end_date:
            filters.append(Expense.expense_date <= end_date)
        
        # Gastos
        expenses = self.db.query(Expense).filter(*filters).all()
        total_expenses = sum(e.amount for e in expenses)
        
        # Pagos
        payment_filters = [
            Payment.organization_id == organization_id,
            Payment.deleted_at.is_(None)
        ]
        
        if start_date:
            payment_filters.append(Payment.payment_date >= start_date)
        if end_date:
            payment_filters.append(Payment.payment_date <= end_date)
        
        payments = self.db.query(Payment).filter(*payment_filters).all()
        total_payments = sum(p.amount for p in payments)
        
        # Facturas
        invoice_filters = [
            Invoice.organization_id == organization_id,
            Invoice.deleted_at.is_(None)
        ]
        
        if start_date:
            invoice_filters.append(Invoice.invoice_date >= start_date)
        if end_date:
            invoice_filters.append(Invoice.invoice_date <= end_date)
        
        invoices = self.db.query(Invoice).filter(*invoice_filters).all()
        total_invoices = sum(i.total_amount for i in invoices)
        
        return {
            "total_expenses": float(total_expenses),
            "total_payments": float(total_payments),
            "total_invoices": float(total_invoices),
            "net_balance": float(total_payments - total_expenses),
            "expenses_count": len(expenses),
            "payments_count": len(payments),
            "invoices_count": len(invoices),
            "period": {
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None
            }
        }
    
    def get_expense_report(
        self,
        organization_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Obtener reporte detallado de gastos"""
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
        
        # Agrupar por categoría
        by_category = {}
        by_status = {}
        
        for expense in expenses:
            # By category
            if expense.category not in by_category:
                by_category[expense.category] = {
                    "count": 0,
                    "amount": Decimal(0),
                    "average": Decimal(0)
                }
            by_category[expense.category]["count"] += 1
            by_category[expense.category]["amount"] += expense.amount
            
            # By status
            if expense.status not in by_status:
                by_status[expense.status] = {
                    "count": 0,
                    "amount": Decimal(0)
                }
            by_status[expense.status]["count"] += 1
            by_status[expense.status]["amount"] += expense.amount
        
        # Calcular promedios
        for category in by_category:
            if by_category[category]["count"] > 0:
                by_category[category]["average"] = (
                    by_category[category]["amount"] / by_category[category]["count"]
                )
        
        total_amount = sum(e.amount for e in expenses)
        
        return {
            "total_expenses": len(expenses),
            "total_amount": float(total_amount),
            "by_category": {
                k: {
                    "count": v["count"],
                    "amount": float(v["amount"]),
                    "average": float(v["average"])
                }
                for k, v in by_category.items()
            },
            "by_status": {
                k: {
                    "count": v["count"],
                    "amount": float(v["amount"])
                }
                for k, v in by_status.items()
            },
            "expenses": [
                {
                    "id": str(e.id),
                    "category": e.category,
                    "description": e.description,
                    "amount": float(e.amount),
                    "status": e.status,
                    "expense_date": e.expense_date.isoformat(),
                    "created_at": e.created_at.isoformat()
                }
                for e in expenses
            ]
        }
    
    def get_payment_report(
        self,
        organization_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Obtener reporte detallado de pagos"""
        query = self.db.query(Payment).filter(
            and_(
                Payment.organization_id == organization_id,
                Payment.deleted_at.is_(None)
            )
        )
        
        if start_date:
            query = query.filter(Payment.payment_date >= start_date)
        if end_date:
            query = query.filter(Payment.payment_date <= end_date)
        
        payments = query.all()
        
        # Agrupar por método de pago
        by_method = {}
        by_status = {}
        
        for payment in payments:
            # By method
            if payment.payment_method not in by_method:
                by_method[payment.payment_method] = {
                    "count": 0,
                    "amount": Decimal(0)
                }
            by_method[payment.payment_method]["count"] += 1
            by_method[payment.payment_method]["amount"] += payment.amount
            
            # By status
            if payment.status not in by_status:
                by_status[payment.status] = {
                    "count": 0,
                    "amount": Decimal(0)
                }
            by_status[payment.status]["count"] += 1
            by_status[payment.status]["amount"] += payment.amount
        
        total_amount = sum(p.amount for p in payments)
        
        return {
            "total_payments": len(payments),
            "total_amount": float(total_amount),
            "by_method": {
                k: {
                    "count": v["count"],
                    "amount": float(v["amount"])
                }
                for k, v in by_method.items()
            },
            "by_status": {
                k: {
                    "count": v["count"],
                    "amount": float(v["amount"])
                }
                for k, v in by_status.items()
            },
            "payments": [
                {
                    "id": str(p.id),
                    "amount": float(p.amount),
                    "payment_method": p.payment_method,
                    "status": p.status,
                    "payment_date": p.payment_date.isoformat(),
                    "member_id": str(p.member_id) if p.member_id else None,
                    "created_at": p.created_at.isoformat()
                }
                for p in payments
            ]
        }
    
    def get_invoice_report(
        self,
        organization_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Obtener reporte detallado de facturas"""
        query = self.db.query(Invoice).filter(
            and_(
                Invoice.organization_id == organization_id,
                Invoice.deleted_at.is_(None)
            )
        )
        
        if start_date:
            query = query.filter(Invoice.invoice_date >= start_date)
        if end_date:
            query = query.filter(Invoice.invoice_date <= end_date)
        
        invoices = query.all()
        
        # Agrupar por estado
        by_status = {}
        
        for invoice in invoices:
            if invoice.status not in by_status:
                by_status[invoice.status] = {
                    "count": 0,
                    "amount": Decimal(0),
                    "tax": Decimal(0)
                }
            by_status[invoice.status]["count"] += 1
            by_status[invoice.status]["amount"] += invoice.total_amount
            by_status[invoice.status]["tax"] += invoice.tax_amount
        
        total_amount = sum(i.total_amount for i in invoices)
        total_tax = sum(i.tax_amount for i in invoices)
        
        return {
            "total_invoices": len(invoices),
            "total_amount": float(total_amount),
            "total_tax": float(total_tax),
            "by_status": {
                k: {
                    "count": v["count"],
                    "amount": float(v["amount"]),
                    "tax": float(v["tax"])
                }
                for k, v in by_status.items()
            },
            "invoices": [
                {
                    "id": str(i.id),
                    "invoice_number": i.invoice_number,
                    "total_amount": float(i.total_amount),
                    "tax_amount": float(i.tax_amount),
                    "status": i.status,
                    "invoice_date": i.invoice_date.isoformat(),
                    "due_date": i.due_date.isoformat(),
                    "member_id": str(i.member_id) if i.member_id else None,
                    "created_at": i.created_at.isoformat()
                }
                for i in invoices
            ]
        }
    
    def get_vendor_performance_report(
        self,
        organization_id: UUID
    ) -> Dict[str, Any]:
        """Obtener reporte de desempeño de proveedores"""
        vendors = self.db.query(Vendor).filter(
            and_(
                Vendor.organization_id == organization_id,
                Vendor.deleted_at.is_(None)
            )
        ).all()
        
        vendor_stats = []
        
        for vendor in vendors:
            # Contar gastos con este proveedor
            expenses = self.db.query(Expense).filter(
                and_(
                    Expense.vendor_id == vendor.id,
                    Expense.deleted_at.is_(None)
                )
            ).all()
            
            total_spent = sum(e.amount for e in expenses)
            
            vendor_stats.append({
                "vendor_id": str(vendor.id),
                "vendor_name": vendor.name,
                "total_expenses": len(expenses),
                "total_spent": float(total_spent),
                "average_expense": float(total_spent / len(expenses)) if expenses else 0,
                "is_active": vendor.is_active
            })
        
        # Ordenar por cantidad gastada
        vendor_stats.sort(key=lambda x: x["total_spent"], reverse=True)
        
        return {
            "total_vendors": len(vendors),
            "vendors": vendor_stats,
            "total_spent_all_vendors": float(sum(v["total_spent"] for v in vendor_stats))
        }
    
    def get_audit_trail(
        self,
        organization_id: UUID,
        entity_type: Optional[str] = None,
        entity_id: Optional[UUID] = None,
        skip: int = 0,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Obtener registro de auditoría"""
        query = self.db.query(AuditLog).filter(
            AuditLog.organization_id == organization_id
        )
        
        if entity_type:
            query = query.filter(AuditLog.entity_type == entity_type)
        
        if entity_id:
            query = query.filter(AuditLog.entity_id == entity_id)
        
        logs = query.order_by(
            desc(AuditLog.created_at)
        ).offset(skip).limit(limit).all()
        
        return [
            {
                "id": str(log.id),
                "entity_type": log.entity_type,
                "entity_id": str(log.entity_id),
                "action": log.action,
                "user_id": str(log.user_id),
                "old_values": log.old_values,
                "new_values": log.new_values,
                "created_at": log.created_at.isoformat()
            }
            for log in logs
        ]
    
    def get_cash_flow_report(
        self,
        organization_id: UUID,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None
    ) -> Dict[str, Any]:
        """Obtener reporte de flujo de efectivo"""
        # Ingresos (pagos recibidos)
        payment_query = self.db.query(Payment).filter(
            and_(
                Payment.organization_id == organization_id,
                Payment.status == PaymentStatus.PAID.value,
                Payment.deleted_at.is_(None)
            )
        )
        
        if start_date:
            payment_query = payment_query.filter(Payment.payment_date >= start_date)
        if end_date:
            payment_query = payment_query.filter(Payment.payment_date <= end_date)
        
        payments = payment_query.all()
        total_inflows = sum(p.amount for p in payments)
        
        # Egresos (gastos pagados)
        expense_query = self.db.query(Expense).filter(
            and_(
                Expense.organization_id == organization_id,
                Expense.status == ExpenseStatus.PAID.value,
                Expense.deleted_at.is_(None)
            )
        )
        
        if start_date:
            expense_query = expense_query.filter(Expense.expense_date >= start_date)
        if end_date:
            expense_query = expense_query.filter(Expense.expense_date <= end_date)
        
        expenses = expense_query.all()
        total_outflows = sum(e.amount for e in expenses)
        
        net_flow = total_inflows - total_outflows
        
        return {
            "total_inflows": float(total_inflows),
            "total_outflows": float(total_outflows),
            "net_flow": float(net_flow),
            "inflows_count": len(payments),
            "outflows_count": len(expenses),
            "period": {
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None
            }
        }
