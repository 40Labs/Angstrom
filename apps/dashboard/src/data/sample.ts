// Synthetic commissioning fixtures only. No real calendar, home, weather or project data.
export const sample = {
  weather: { location: 'Example location', temperature: 29, condition: 'Mostly clear', high: 34, low: 23 },
  calendar: [
    { title: 'Development session', time: 'Tomorrow · 7:00 PM' },
    { title: 'Project review', time: 'Saturday · 10:00 AM' },
  ],
  project: { title: 'Example project', phase: 'Phase I', status: '3 tasks in progress' },
  home: { temperature: 68, lights: 'Off', alarm: '6:30 AM' },
  conversation: {
    prompt: 'What should I work on next?',
    response: 'This is a sample response. The assistant interface is ready for future native tools and AI integration.',
    actions: ['Run backend tests', 'Build the dashboard', 'Verify live state updates'],
  },
} as const;
