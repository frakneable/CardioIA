import { fireEvent, render, screen } from '@testing-library/react-native';
import * as ImagePicker from 'expo-image-picker';

import App from './App';
import { classificar } from './src/api';

jest.mock('expo-image-picker', () => ({ launchImageLibraryAsync: jest.fn() }));
jest.mock('react-native-safe-area-context', () => require('react-native-safe-area-context/jest/mock').default);
jest.mock('./src/api', () => ({ classificar: jest.fn() }));

const AVISO = 'Protótipo acadêmico (FIAP), não é diagnóstico';

function escolhe(asset) {
  ImagePicker.launchImageLibraryAsync.mockResolvedValue({ canceled: false, assets: [asset] });
}

beforeEach(() => jest.clearAllMocks());

test('Analisar fica desabilitado até escolher uma imagem', async () => {
  await render(<App />);
  expect(screen.getByRole('button', { name: 'Analisar' })).toBeDisabled();
});

test('escolhe o raio-X, analisa e mostra a categoria detectada', async () => {
  const asset = { uri: 'file:///rx.png', mimeType: 'image/png' };
  escolhe(asset);
  classificar.mockResolvedValue({ classe: 'Cardiomegalia', probabilidade: 0.957, limiar: 0.41, modelo: 'resnet50', aviso: AVISO });

  await render(<App />);
  await fireEvent.press(screen.getByText('Escolher raio-X'));
  expect(await screen.findByLabelText('Raio-X escolhido')).toBeOnTheScreen();

  await fireEvent.press(screen.getByRole('button', { name: 'Analisar' }));
  expect(await screen.findByText('Cardiomegalia')).toBeOnTheScreen();
  expect(screen.getByText('Categoria detectada')).toBeOnTheScreen();
  expect(screen.getByText('96%')).toBeOnTheScreen();
  expect(screen.getByText(AVISO)).toBeOnTheScreen();
  expect(classificar).toHaveBeenCalledWith(asset, expect.stringMatching(/:5050$/));
});

test('usa o servidor digitado e mostra o resultado Normal', async () => {
  escolhe({ uri: 'file:///normal.png' });
  classificar.mockResolvedValue({ classe: 'Normal', probabilidade: 0.0085, limiar: 0.41, modelo: 'resnet50', aviso: AVISO });

  await render(<App />);
  await fireEvent.changeText(screen.getByLabelText('Endereço do servidor'), 'http://192.168.0.10:5050');
  await fireEvent.press(screen.getByText('Escolher raio-X'));
  await screen.findByLabelText('Raio-X escolhido');
  await fireEvent.press(screen.getByRole('button', { name: 'Analisar' }));

  expect(await screen.findByText('Normal')).toBeOnTheScreen();
  expect(screen.getByText('1%')).toBeOnTheScreen();
  expect(classificar).toHaveBeenCalledWith(expect.anything(), 'http://192.168.0.10:5050');
});

test('erro da API aparece na tela', async () => {
  escolhe({ uri: 'file:///laudo.png' });
  classificar.mockRejectedValue(new Error('o arquivo enviado não é uma imagem válida (use PNG ou JPEG)'));

  await render(<App />);
  await fireEvent.press(screen.getByText('Escolher raio-X'));
  await screen.findByLabelText('Raio-X escolhido');
  await fireEvent.press(screen.getByRole('button', { name: 'Analisar' }));

  expect(await screen.findByRole('alert')).toHaveTextContent('o arquivo enviado não é uma imagem válida (use PNG ou JPEG)');
});

test('cancelar o seletor não muda a tela', async () => {
  ImagePicker.launchImageLibraryAsync.mockResolvedValue({ canceled: true, assets: null });
  await render(<App />);
  await fireEvent.press(screen.getByText('Escolher raio-X'));
  await Promise.resolve();
  expect(screen.queryByLabelText('Raio-X escolhido')).toBeNull();
  expect(screen.getByRole('button', { name: 'Analisar' })).toBeDisabled();
});
