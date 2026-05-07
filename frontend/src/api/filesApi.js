import axiosClient from './axiosClient';

export const filesApi = {
  uploadFile: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return axiosClient.post('/files/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },
  
  getFiles: () => axiosClient.get('/files/'),
  
  getFileStatus: (fileId) => axiosClient.get(`/files/${fileId}/status`),
  
  deleteFile: (fileId) => axiosClient.delete(`/files/${fileId}`),
  
  getSummary: (fileId) => axiosClient.get(`/summary/${fileId}`),
};
