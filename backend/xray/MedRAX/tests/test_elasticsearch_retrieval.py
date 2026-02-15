"""
Tests for Elasticsearch hybrid retrieval.
"""

import pytest
import os
from unittest.mock import Mock, patch, MagicMock
from medagent.types import StructuredFinding
from medagent.retrieval import (
    retrieve_similar_cases,
    _generate_embedding,
    _blend_scores
)


class TestBlendScores:
    """Tests for score blending function."""
    
    def test_blend_scores(self):
        """Test score blending."""
        # Equal weights
        result = _blend_scores(0.5, 0.5, bm25_weight=0.5)
        assert 0.4 < result < 0.6  # Should be around 0.5
        
        # BM25 dominant
        result = _blend_scores(1.0, 0.0, bm25_weight=0.8)
        assert result > 0.5
        
        # Vector dominant
        result = _blend_scores(0.0, 1.0, bm25_weight=0.2)
        assert result > 0.5
    
    def test_blend_scores_clamping(self):
        """Test that blended scores are clamped to [0, 1]."""
        result = _blend_scores(100.0, 0.0, bm25_weight=0.4)
        assert 0.0 <= result <= 1.0
        
        result = _blend_scores(-10.0, 0.0, bm25_weight=0.4)
        assert 0.0 <= result <= 1.0


class TestGenerateEmbedding:
    """Tests for embedding generation."""
    
    @patch.dict(os.environ, {"JINA_API_KEY": "test_key"})
    @patch('medagent.retrieval.requests.post')
    def test_generate_embedding_jina(self, mock_post):
        """Test Jina v2 embedding generation."""
        mock_response = Mock()
        mock_response.json.return_value = {
            "data": [{"embedding": [0.1] * 1024}]
        }
        mock_response.raise_for_status = Mock()
        mock_post.return_value = mock_response
        
        embedding = _generate_embedding("test text")
        
        assert len(embedding) == 1024
        assert embedding[0] == 0.1
        mock_post.assert_called_once()
    
    @patch.dict(os.environ, {}, clear=True)
    @patch('medagent.retrieval.SentenceTransformer')
    def test_generate_embedding_sentence_transformers(self, mock_st):
        """Test sentence-transformers fallback."""
        mock_model = Mock()
        mock_model.encode.return_value = [0.2] * 384
        mock_st.return_value = mock_model
        
        embedding = _generate_embedding("test text")
        
        assert len(embedding) == 1024
        assert embedding[0] == 0.2
        assert embedding[383] == 0.2
        assert embedding[384] == 0.0  # Padding


class TestRetrieveSimilarCases:
    """Tests for case retrieval."""
    
    def test_retrieve_fixtures_fallback(self):
        """Test fallback to fixtures when Elasticsearch not available."""
        # Clear Elasticsearch env vars
        with patch.dict(os.environ, {}, clear=True):
            findings = [
                StructuredFinding(label="opacity", confidence=0.9, location="right lower lobe")
            ]
            
            results = retrieve_similar_cases(
                "opacity in right lower lobe",
                findings,
                top_k=3
            )
            
            assert len(results) > 0
            assert all(isinstance(r, RetrievedCase) for r in results)
            assert results[0].similarity_score >= 0.0
    
    @patch.dict(os.environ, {
        "ELASTIC_CLOUD_ID": "test_cloud_id",
        "ELASTIC_API_KEY": "test_api_key"
    })
    @patch('medagent.retrieval.Elasticsearch')
    def test_retrieve_elasticsearch_success(self, mock_es_class):
        """Test Elasticsearch retrieval when available."""
        # Mock Elasticsearch client
        mock_client = Mock()
        mock_client.ping.return_value = True
        mock_client.search.return_value = {
            "hits": {
                "hits": [
                    {
                        "_score": 5.0,
                        "_source": {
                            "case_id": "test_case_1",
                            "findings_text": "opacity in right lower lobe",
                            "impression_text": "pneumonia",
                            "structured_findings": [{"label": "opacity", "confidence": 0.9}]
                        },
                        "knn": {"score": 0.85}
                    }
                ]
            }
        }
        mock_es_class.return_value = mock_client
        
        # Mock embedding generation
        with patch('medagent.retrieval._generate_embedding', return_value=[0.1] * 1024):
            findings = [
                StructuredFinding(label="opacity", confidence=0.9, location="right lower lobe")
            ]
            
            results = retrieve_similar_cases(
                "opacity in right lower lobe",
                findings,
                top_k=3
            )
            
            assert len(results) > 0
            assert results[0].case_id == "test_case_1"
            assert results[0].similarity_score > 0.0
            mock_client.search.assert_called_once()
    
    @patch.dict(os.environ, {
        "ELASTIC_CLOUD_ID": "test_cloud_id",
        "ELASTIC_API_KEY": "test_api_key"
    })
    @patch('medagent.retrieval.Elasticsearch')
    def test_retrieve_elasticsearch_fallback_on_error(self, mock_es_class):
        """Test fallback to fixtures when Elasticsearch fails."""
        # Mock Elasticsearch client that fails
        mock_client = Mock()
        mock_client.ping.return_value = False
        mock_es_class.return_value = mock_client
        
        findings = [
            StructuredFinding(label="opacity", confidence=0.9, location="right lower lobe")
        ]
        
        results = retrieve_similar_cases(
            "opacity in right lower lobe",
            findings,
            top_k=3
        )
        
        # Should fallback to fixtures
        assert len(results) > 0
        assert all(isinstance(r, RetrievedCase) for r in results)

