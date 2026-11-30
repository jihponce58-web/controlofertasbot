const { Client, LocalAuth } = require('whatsapp-web.js');

const client = new Client({
  authStrategy: new LocalAuth({
    dataPath: '/data/whatsapp'
  }),
  puppeteer: {
    headless: true,
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  }
});

client.on('ready', () => {
  console.log('Control de Ofertas WhatsApp conectado');
});

client.on('qr', () => {
  console.log('Vinculacion de WhatsApp pendiente');
});

client.on('message', async (msg) => {
  try {
    const chat = await msg.getChat();

    if (!chat.isGroup || msg.fromMe) return;

    const grupos = (process.env.WA_GROUP_IDS || '')
      .split(',').map(x => x.trim());

    if (!grupos.includes(chat.id._serialized)) return;

    const autor = chat.participants.find(
      p => p.id._serialized === msg.author
    );

    if (!autor || autor.isAdmin || autor.isSuperAdmin) return;

    const texto = (msg.body || '').trim();

    const enlaces = /chat\.whatsapp\.com|whatsapp\.com\/channel|t\.me\/|telegram\.me\//i;

    const saludos = /^(hola|buenos dias|buenos días|buenas tardes|buenas noches|gracias|saludos|ok|perfecto)[\s!.,]*$/i;

    const emojis = /\p{Extended_Pictographic}/u;

    const eliminar =
      msg.type === 'sticker' ||
      enlaces.test(texto) ||
      saludos.test(texto) ||
      emojis.test(texto) ||
      msg.hasQuotedMsg;

    if (eliminar) {
      await msg.delete(true);
      console.log('Mensaje eliminado');
    }

  } catch (error) {
    console.error('Error de moderacion:', error.message);
  }
});

client.initialize();
