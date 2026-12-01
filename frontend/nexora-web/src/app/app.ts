import { Component } from '@angular/core';

@Component({
  selector: 'app-root',
  standalone: true,
  template: `
    <main class="welcome">
      <section class="brand">
        <div class="logo">N</div>

        <h1>NEXORA</h1>

        <p>Smart Residential Management</p>

        <span class="status">
          Plataforma en desarrollo
        </span>
      </section>
    </main>
  `,
  styles: [`
    :host {
      display: block;
      min-height: 100vh;
    }

    .welcome {
      min-height: 100vh;
      display: flex;
      justify-content: center;
      align-items: center;
      background: #101b2b;
      color: white;
      font-family: Arial, sans-serif;
      text-align: center;
    }

    .brand {
      padding: 40px;
    }

    .logo {
      width: 75px;
      height: 75px;
      display: grid;
      place-items: center;
      margin: auto;
      border-radius: 20px;
      background: #1688d4;
      font-size: 40px;
      font-weight: bold;
    }

    h1 {
      font-size: 42px;
      letter-spacing: 6px;
      margin-bottom: 5px;
    }

    p {
      color: #9eb3ca;
    }

    .status {
      display: inline-block;
      margin-top: 20px;
      padding: 10px 18px;
      border-radius: 20px;
      background: #183d36;
      color: #62ddb0;
      font-size: 13px;
    }
  `]
})
export class App {
}
