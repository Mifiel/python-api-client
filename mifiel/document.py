from mifiel import Base
import mimetypes
import os
from os.path import basename
import requests
try:
    import simplejson as json
except ImportError:
    import json

class Document(Base):
  def __init__(self, client):
    Base.__init__(self, client, 'documents')

  @staticmethod
  def find(client, doc_id):
    doc = Document(client)
    doc.process_request('get', url=doc.url(doc_id))
    return doc

  @staticmethod
  def all(client):
    base = Document(client)
    response = base.execute_request('get', url=base.url())
    result = []
    for single in response.json():
      obj = Document(client)
      obj.set_data(single)
      result.append(obj)
    return result

  def save(self):
    if self.id is None:
      return False
    self.process_request('patch', url=self.url(self.id), data=self.get_data())

  @staticmethod
  def create(client, signatories, **kwargs):
    file = kwargs.get('file')
    dhash = kwargs.get('dhash')
    name = kwargs.get('name')
    if not file and not dhash:
      raise ValueError('Either file or hash must be provided')
    if file and dhash:
      raise ValueError('Only one of file or hash must be provided')
    if dhash and not name:
      raise ValueError('A name is required when using hash')

    data = kwargs.copy()
    data.pop('file', None)
    signatory_array_fields = []
    for index, item in enumerate(signatories):
      for key, val in item.items():
        if key == 'allowed_signature_methods' and isinstance(val, list):
          for method in val:
            signatory_array_fields.append(
              (f'signatories[{index}][{key}][]', method)
            )
        else:
          data[f'signatories[{index}][{key}]'] = val

    if 'viewers' in data:
      viewers = data.pop('viewers')
      for index, item in enumerate(viewers):
        for key, val in item.items():
          data.update(
            {'viewers[' + str(index) + '][' + str(key) + ']': val}
          )

    if 'callback_url' in kwargs:
      data['callback_url'] = kwargs.get('callback_url')
    if dhash:
      data['original_hash'] = data.pop('dhash')

    if signatory_array_fields:
      data = list(data.items()) + signatory_array_fields

    doc = Document(client)
    if file:
      mimetype = mimetypes.guess_type(str(file))[0]
      with open(file, 'rb') as upload:
        files = {'file': (basename(upload.name), upload, mimetype)}
        doc.process_request('post', data=data, files=files)
    else:
      doc.process_request('post', data=data)
    return doc

  def request_signature(self, signer, cc=None):
    path = '{}/{}'.format(self.id, 'request_signature')
    data = {
      'email': signer,
      'cc': cc
    }
    response = self.execute_request('post', url=self.url(path), json=data)
    return response.json()

  @staticmethod
  def delete(client, doc_id):
    base = Document(client)
    response = base.execute_request('delete', url=base.url(doc_id))
    try:
      return response.json()
    except json.JSONDecodeError:
      if response.status_code in [204, 205]:
        # if the response body is empty returns a dictionary with the success response
        return {'status': 'success'}
      else:
        return response.text

  @staticmethod
  def create_from_template(client, args={}):
    call = Base(client, 'templates')
    path = '{}/{}'.format(args['template_id'], 'generate_document')
    response = call.execute_request('post', url=call.url(path), json=args)
    doc = Document(client)
    doc.set_data(response)
    return doc

  @staticmethod
  def create_many_from_template(client, args={}):
    call = Base(client, 'templates')
    url = '{}/{}'.format(args['template_id'], 'generate_documents')
    response = call.execute_request('post', url=call.url(url), json=args)
    return response.json()

  def save_file(self, path):
    url_ = self.url('{}/file').format(self.id)
    response = requests.get(url_, auth=self.client.auth, timeout=self._request_timeout())
    response.raise_for_status()
    self._ensure_parent_dir(path)
    with open(path, 'wb') as file_:
      file_.write(response.content)

  def save_file_signed(self, path):
    url_ = self.url('{}/file_signed').format(self.id)
    response = requests.get(url_, auth=self.client.auth, timeout=self._request_timeout())
    response.raise_for_status()
    self._ensure_parent_dir(path)
    with open(path, 'wb') as file_:
      file_.write(response.content)

  def save_xml(self, path):
    url_ = self.url('{}/xml').format(self.id)
    response = requests.get(url_, auth=self.client.auth, timeout=self._request_timeout())
    response.raise_for_status()
    self._ensure_parent_dir(path)
    with open(path, 'w') as file_:
      file_.write(response.text)

  def _request_timeout(self):
    return self.client.timeout if self.client.timeout else 30

  @staticmethod
  def _ensure_parent_dir(path):
    directory = os.path.dirname(path)
    if directory:
      os.makedirs(directory, exist_ok=True)
