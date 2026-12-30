# Appendix A · Recovered code

The April 2026 team report *Healthcare diagnosis using regression analysis* at CVR College of Engineering includes the following JavaScript excerpts on printed pages 37–45 (PDF pages 46–54). The text comes from the PDF. Page numbers, page breaks and extra blank lines have been normalized. Names like `main.jsx` follow the report.

These are **incomplete archival excerpts**. The appendix describes a different part of the work, handling users, appointments and authentication with Express, Socket.IO and Supabase. It does not contain the Python models or the code for the screenshots. The AI Based Health Care Diagnostics demo does not import or execute this code.

The server listing repeats part of the setup, refers to omitted routes and helpers, and ends with a fragment of another handler. It is preserved for reference. Do not deploy these snippets or add service credentials to the public repository.

## Client setup (main.jsx, p. 37)

```javascript
import { createClient } from '@supabase/supabase-js';
  import dotenv from 'dotenv';
  dotenv.config();
  const url = process.env.SUPABASE_URL;
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  let supabase = null;
  export function getSupabase() {
  if (!url || !key) {
      throw new Error('Missing Supabase credentials');
      }
      if (!supabase) {
          supabase = createClient(url, key, {
           auth: { persistSession: false } });
      }
      return supabase;
  }
```

## Repository functions (Repos.js, pp. 37–39)

```javascript
import { getSupabase } from './supabase.js';
  const db = getSupabase();
// USER
  export const userFindByEmail = async (email) => {
      const { data } = await db.from('users').select('*').eq('email', email).single();
      return data;
  };
export const userCreate = async (user) => {
 const { data } = await db.from('users').insert([user]).select().single();
 return data;
};
// DOCTOR
export const doctorCreate = async (doctor) => {
 return await db.from('doctors').insert([doctor]);
};
// APPOINTMENT
export const appointmentCreate = async (appointment) => {
 const { data } = await db.from('appointments').insert([appointment]).select().single();
 return data.id;
};
export const appointmentFindExisting = async (doctorId, date, time) => {
 const { data } = await db
 .from('appointments')
     .select('*')
     .eq('doctor_id', doctorId)
     .eq('appointment_date', date)
     .eq('time_slot', time)
     .single();
 return data;
};
   export const appointmentsByPatient = async (patientId) => {
    const { data } = await db
        .from('appointments')
        .select('*')
        .eq('patient_id', patientId);
    return data;
   };
```

## Authentication middleware (p. 39)

```javascript
import jwt from 'jsonwebtoken';
   export const authenticate = (req, res, next) => {
    const token = req.headers.authorization?.split(' ')[1];
    if (!token) {
        return res.status(401).json({ message: 'Unauthorized' }); }
try {
        const decoded = jwt.verify(token, process.env.JWT_SECRET);
        req.user = decoded;
        next();
    } catch {
        return res.status(403).json({ message: 'Invalid token' });
    }
   };
```

## First server.js listing and appointment handler (pp. 39–43)

```javascript
import express from 'express';
   import cors from 'cors';
  import dotenv from 'dotenv';
  import helmet from 'helmet';
  import rateLimit from 'express-rate-limit';
  import { createServer } from 'http';
  import { Server } from 'socket.io';
  import authRoutes from './routes/auth.js';
  import appointmentRoutes from './routes/appointments.js';
    dotenv.config();
const app = express();
const server = createServer(app);
  // Middleware
  app.use(cors({ origin: process.env.CLIENT_URL }));
  app.use(express.json());
  app.use(helmet());
  app.use(rateLimit({
    windowMs: 15 * 60 * 1000,
    max: 100
  }));
  // Routes
  app.use('/api', authRoutes);
  app.use('/api/appointments', appointmentRoutes);
  // Health Check
  app.get('/api/health', (req, res) => {
    res.json({ status: 'OK' });
  });
// Socket.IO
const io = new Server(server, {
cors: { origin: process.env.CLIENT_URL }
  });io.on('connection', (socket) => {
    console.log('User connected:', socket.id);
    socket.on('join-room', (room) => {
     socket.join(room);
    });
    socket.on('disconnect', () => {
     console.log('User disconnected');
    });
  });
  // Start Server
  const PORT = process.env.PORT || 5050;
  server.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
  });
  app.post('/api/book-appointment', async (req, res) => {
    const { doctorId, date, time, reason, email } = req.body;
    try {
     if (!doctorId || !date || !time || !reason || !email) {
    return res.status(400).json({
     success: false,
     message: 'Missing required fields'
    });
}
const patient = await repos.userFindByEmail(email);
if (!patient) {
    return res.status(400).json({
     success: false,
     message: 'Patient not found'
    });
}
const appointmentId = await repos.appointmentCreate({
    patient_id: patient.id,
    doctor_id: doctorId,
    appointment_date: date,
    time_slot: time,
    reason,
    status: 'pending'
});
res.json({
    success: true,
    message: 'Appointment booked successfully',
    appointmentId
  });
 } catch (err) {
  res.status(500).json({
      success: false,
      message: getErrorMessage(err, 'Booking failed')
  }); }
});
```

## Repeated server.js and trailing fragment (pp. 43–45)

```javascript
// server.js
import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import helmet from 'helmet';
import rateLimit from 'express-rate-limit';
import { createServer } from 'http';
import { Server } from 'socket.io';
import authRoutes from './routes/auth.js';
import appointmentRoutes from './routes/appointments.js';
dotenv.config();
const app = express();
const server = createServer(app);
// Middleware
app.use(cors({ origin: process.env.CLIENT_URL }));
app.use(express.json());
app.use(helmet());
app.use(rateLimit({
 windowMs: 15 * 60 * 1000,
max: 100
}));
// Routes
app.use('/api', authRoutes);
app.use('/api/appointments', appointmentRoutes);
// Health Check API
app.get('/api/health', (req, res) => {
 res.json({ status: 'Server Running Successfully' });
});
// Socket.IO Integration
const io = new Server(server, {
 cors: {
  origin: process.env.CLIENT_URL }});
io.on('connection', (socket) => {
 console.log('User Connected:', socket.id);
 socket.on('join-room', (room) => {
  socket.join(room);
 });
 socket.on('disconnect', () => {
  console.log('User Disconnected');
       });
      });
      // Server Start
      const PORT = process.env.PORT || 5050;
      server.listen(PORT, () => {
       console.log(`Server running on port ${PORT}`);
      });
      const list = await repos.appointmentsFetchPopulatedForPatient(patient.id); return
      res.json(list.map((a) => serializeAppointment(a as unknown)));
      } catch (err) {
      return res.status(500).json({
      message: getErrorMessage(err, 'Failed to list appointments')
      });
  }
});
```
