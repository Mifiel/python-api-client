import json
from unittest.mock import patch

import pytest
import requests
import responses

from mifiel import Client, Document


@pytest.fixture
def document():
  client = Client('test-app-id', 'test-secret')
  client.set_base_url('http://localhost:3000')
  document = Document(client)
  document.id = 'document-id'
  return document


@responses.activate
@pytest.mark.parametrize('method,endpoint', [
  ('save_file_signed', 'file_signed'), ('save_xml', 'xml'),
])
def test_failed_download_does_not_overwrite_existing_file(document, tmp_path, method, endpoint):
  path = tmp_path / 'existing'
  path.write_bytes(b'keep existing contents')
  responses.get(document.url(f'document-id/{endpoint}'), status=423)
  with pytest.raises(requests.HTTPError):
    getattr(document, method)(path)
  assert path.read_bytes() == b'keep existing contents'


@responses.activate
def test_xml_is_written_as_original_bytes(document, tmp_path):
  payload = '<?xml version="1.0" encoding="UTF-8"?><name>José</name>'.encode()
  responses.get(document.url('document-id/xml'), body=payload,
                content_type='application/xml')
  path = tmp_path / 'signature.xml'
  document.save_xml(path)
  assert path.read_bytes() == payload


@pytest.mark.parametrize('operation,args', [
  ('save_xml', ['unused.xml']),
])
def test_document_id_required_before_network(document, operation, args):
  document.id = None
  with pytest.raises(ValueError, match='Document id'):
    getattr(document, operation)(*args)