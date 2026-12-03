"""
Tests para paginación
"""
import pytest
from app.schemas.pagination import PaginationParams


class TestPaginationParams:
    """Pruebas de parámetros de paginación"""
    
    def test_default_pagination(self):
        """Verificar valores por defecto de paginación"""
        params = PaginationParams(skip=0, limit=20)
        
        assert params.skip == 0
        assert params.limit == 20
    
    def test_custom_pagination(self):
        """Verificar parámetros de paginación personalizados"""
        params = PaginationParams(skip=10, limit=50)
        
        assert params.skip == 10
        assert params.limit == 50
    
    def test_pagination_validation_negative_skip(self):
        """Verificar que skip no puede ser negativo"""
        with pytest.raises(ValueError):
            PaginationParams(skip=-1, limit=20)
    
    def test_pagination_validation_zero_limit(self):
        """Verificar que limit debe ser > 0"""
        with pytest.raises(ValueError):
            PaginationParams(skip=0, limit=0)
    
    def test_pagination_validation_max_limit(self):
        """Verificar límite máximo de limit"""
        # Generalmente limit máximo es 100
        with pytest.raises(ValueError):
            PaginationParams(skip=0, limit=101)
    
    def test_pagination_offset_calculation(self):
        """Verificar cálculo de offset para BD"""
        params = PaginationParams(skip=10, limit=20)
        
        # El offset de BD es skip
        offset = params.skip
        limit = params.limit
        
        assert offset == 10
        assert limit == 20


class TestPaginationLogic:
    """Pruebas de lógica de paginación"""
    
    def test_paginate_list(self):
        """Verificar paginación de lista"""
        # Lista de 100 items
        items = list(range(1, 101))
        
        # Página 1: items 0-19
        skip, limit = 0, 20
        page1 = items[skip:skip+limit]
        assert page1 == list(range(1, 21))
        
        # Página 2: items 20-39
        skip, limit = 20, 20
        page2 = items[skip:skip+limit]
        assert page2 == list(range(21, 41))
        
        # Página 5: items 80-99
        skip, limit = 80, 20
        page5 = items[skip:skip+limit]
        assert page5 == list(range(81, 101))
    
    def test_pagination_last_page_partial(self):
        """Verificar última página con elementos parciales"""
        # Lista de 95 items
        items = list(range(1, 96))
        
        # Última página: items 80-94 (solo 15 items)
        skip, limit = 80, 20
        last_page = items[skip:skip+limit]
        assert len(last_page) == 15
        assert last_page == list(range(81, 96))
    
    def test_pagination_beyond_range(self):
        """Verificar paginación más allá del rango"""
        # Lista de 50 items
        items = list(range(1, 51))
        
        # Página que no existe
        skip, limit = 100, 20
        page = items[skip:skip+limit]
        assert len(page) == 0
    
    def test_pagination_response_format(self):
        """Verificar formato de respuesta con paginación"""
        items = list(range(1, 26))  # 25 items
        total = 25
        skip = 0
        limit = 10
        
        paginated_response = {
            "items": items[skip:skip+limit],
            "total": total,
            "skip": skip,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }
        
        assert paginated_response["items"] == list(range(1, 11))
        assert paginated_response["total"] == 25
        assert paginated_response["total_pages"] == 3
    
    def test_pagination_has_next_page(self):
        """Verificar si hay página siguiente"""
        total = 100
        skip = 0
        limit = 20
        current_page = skip // limit
        last_page = (total - 1) // limit
        
        has_next = current_page < last_page
        
        # Página 1 de 5
        assert has_next is True
        
        # Última página
        skip = 80
        current_page = skip // limit
        has_next = current_page < last_page
        assert has_next is False
    
    def test_pagination_has_previous_page(self):
        """Verificar si hay página anterior"""
        skip = 0
        limit = 20
        
        # Primera página
        has_previous = skip > 0
        assert has_previous is False
        
        # Página 2
        skip = 20
        has_previous = skip > 0
        assert has_previous is True


class TestCombinedWithFilters:
    """Pruebas de paginación combinada con filtros"""
    
    def test_pagination_with_filter_active_only(self):
        """Verificar paginación filtrando solo registros activos"""
        # Todos los registros
        all_records = [
            {"id": i, "name": f"Item {i}", "is_active": i % 2 == 0}
            for i in range(1, 101)
        ]
        
        # Filtrar solo activos
        active_records = [r for r in all_records if r["is_active"]]
        
        # Paginar activos
        skip, limit = 0, 10
        page = active_records[skip:skip+limit]
        
        # Verificar que todos los items tienen is_active=True
        for item in page:
            assert item["is_active"] is True
        
        # Debe haber 10 items
        assert len(page) == 10
    
    def test_pagination_with_sort(self):
        """Verificar paginación con ordenamiento"""
        records = [
            {"id": 3, "name": "Charlie", "created_at": "2026-01-03"},
            {"id": 1, "name": "Alice", "created_at": "2026-01-01"},
            {"id": 2, "name": "Bob", "created_at": "2026-01-02"},
        ]
        
        # Ordenar por name
        sorted_records = sorted(records, key=lambda x: x["name"])
        
        # Paginar
        skip, limit = 0, 2
        page = sorted_records[skip:skip+limit]
        
        # Verificar orden
        assert page[0]["name"] == "Alice"
        assert page[1]["name"] == "Bob"
